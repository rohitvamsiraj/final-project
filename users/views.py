from django.shortcuts import render
# Create your views here.
from django.shortcuts import render, HttpResponse
from django.contrib import messages
from .forms import UserRegistrationForm
from .models import UserRegistrationModel
# Create your views here.

def UserRegisterActions(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            print('Data is Valid')
            form.save()
            messages.success(request, 'You have been successfully registered')
            form = UserRegistrationForm()
            return render(request, 'userRegistration.html', {'form': form})
        else:
            messages.success(request, 'Email or Mobile Already Existed')
            print("Invalid form")
    else:
        form = UserRegistrationForm()
    return render(request, 'userRegistration.html', {'form': form})


def UserLoginCheck(request):
    if request.method == "POST":
        loginid = request.POST.get('loginid')
        pswd = request.POST.get('pswd')
        print("Login ID = ", loginid, ' Password = ', pswd)
        try:
            check = UserRegistrationModel.objects.get(
                loginid=loginid, password=pswd)
            status = check.status
            print('Status is = ', status)
            if status == "activated":
                request.session['id'] = check.id
                request.session['loggeduser'] = check.name
                request.session['loginid'] = loginid
                request.session['email'] = check.email
                print("User id At", check.id, status)
                return render(request, 'users/UserHomePage.html', {})
            else:
                messages.success(request, 'Your Account Not at activated')
                return render(request, 'UserLogin.html')
        except Exception as e:
            print('Exception is ', str(e))
            pass
        messages.success(request, 'Invalid Login id and password')
    return render(request, 'UserLogin.html', {})


def UserHome(request):

    return render(request, 'users/UserHomePage.html', {})


# views.py
from django.shortcuts import render
import os
import pandas as pd
import numpy as np
import librosa
from sklearn.model_selection import train_test_split
from sklearn.svm import SVC
from sklearn.metrics import classification_report, accuracy_score

def training(request):
    import os
    import pandas as pd
    import numpy as np
    import librosa
    from sklearn.model_selection import train_test_split
    from sklearn.svm import SVC
    from sklearn.metrics import classification_report, confusion_matrix

    # Define the target classes to include
    target_classes = ["normal", "murmur", "extrahls", "artifact"]
    
    set_a = os.path.join(settings.MEDIA_ROOT, 'set_a.csv')
    set_b = os.path.join(settings.MEDIA_ROOT, 'set_b.csv')
    # Load the CSV files
    set_a = pd.read_csv(set_a)
    set_b = pd.read_csv(set_b)

    # Combine the two datasets (if necessary)
    data = pd.concat([set_a, set_b], ignore_index=True)

    # Filter the dataset to include only rows with labels in the target classes
    data = data[data['label'].isin(target_classes)]

    # Check the structure of the filtered dataset
    print(data.head())

    # Function to extract features from audio files
    def extract_features(file_path):
        # Load audio file
        audio, sr = librosa.load(file_path, sr=None)

        # Extract features (e.g., MFCC)
        mfccs = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=13)

        # Return the mean of the MFCC features
        return np.mean(mfccs.T, axis=0)

    # List to hold features and labels
    features = []
    labels = []

    # Loop through each row in the dataset
    for index, row in data.iterrows():
        # Assuming the CSV has a 'filename' and 'label' column
        filename = row['fname']  # Change to your actual column name if needed
        label = row['label']  # Change to your actual column name if needed

        # Construct the full path to the audio file
        file_path = os.path.join(settings.MEDIA_ROOT, filename)

        # Extract features if the file exists
        if os.path.exists(file_path):
            mfcc_features = extract_features(file_path)
            features.append(mfcc_features)
            labels.append(label)

    # Convert to numpy arrays
    X = np.array(features)
    y = np.array(labels)

    # Split the dataset into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Create and train the SVM model
    svm_model = SVC(kernel='linear')
    svm_model.fit(X_train, y_train)

    # Make predictions
    y_pred = svm_model.predict(X_test)

    acc = accuracy_score(y_test, y_pred)
    print("accuracy",acc)
    report = classification_report(y_test, y_pred, output_dict=True)

    print(report)
    report_processed = {}
    for label, metrics in report.items():
        if isinstance(metrics, dict):  # Check if metrics is a dictionary
            metrics_processed = {}
            for metric_name, value in metrics.items():
                new_key = metric_name.replace("-", "_")
                metrics_processed[new_key] = value
            report_processed[label] = metrics_processed
        else:
            # If it's a float (like overall accuracy), keep it as is
            report_processed[label] = metrics # Output as dictionary for HTML rendering

    # Render to template
    return render(request, 'users/train.html', {'accuracy': acc, 'report': report_processed})
  






from django.shortcuts import render
from django.http import HttpResponse
from .forms import UploadFileForm
import librosa
import numpy as np
import os
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
import joblib
from django.conf import settings

# Load the model and scaler

model_path = os.path.join(settings.MEDIA_ROOT, 'svm_model_filtered.joblib')
print('model_path',model_path)

svm_model = joblib.load(model_path)


# Function to extract features from an audio file
def extract_features(file_path):
    audio, sr = librosa.load(file_path, sr=None)
    mfccs = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=13)
    return np.mean(mfccs.T, axis=0)

def prediction(request):
    from django.conf import settings
    prediction_result = None

    if request.method == "POST":
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            audio_file = request.FILES['file']
            file_path = os.path.join(settings.MEDIA_ROOT, audio_file.name)
            
            
            # Save the uploaded file to a temporary location
            with open(file_path, 'wb+') as destination:
                for chunk in audio_file.chunks():
                    destination.write(chunk)
            
            # Extract features from the audio file
            features = extract_features(file_path).reshape(1, -1)


            # Predict label
            prediction_result = svm_model.predict(features)[0]
            
            # Clean up: delete the temporary file after prediction
            os.remove(file_path)
    
    else:
        form = UploadFileForm()
    
    return render(request, 'users/predict.html', {'form': form, 'prediction_result': prediction_result})
