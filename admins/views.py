from django.shortcuts import render
from django.contrib import messages
from users.forms import UserRegistrationForm
from users.models import UserRegistrationModel

# Create your views here.
def AdminLoginCheck(request):
    if request.method == 'POST':
        usrid = request.POST.get('loginid')
        pswd = request.POST.get('pswd')
        print("User ID is = ", usrid)
        if usrid == 'admin' and pswd == 'admin':
            return render(request, 'admins/AdminHome.html')
        else:
            messages.success(request, 'Please Check Your Login Details')
    return render(request, 'AdminLogin.html', {})

def AdminHome(request):
    return render(request, 'admins/AdminHome.html')

def RegisterUsersView(request):
    data = UserRegistrationModel.objects.all()
    return render(request,'admins/viewuserregister.html',{'data':data})


# def ActivaUsers(request):
#     if request.method == 'GET':
#         id = request.GET.get('uid')
#         status = 'activated'
#         print("PID = ", id, status)
#         UserRegistrationModel.objects.filter(id=id).update(status=status)
#         data = UserRegistrationModel.objects.all()
#         return render(request,'admins/viewregisterusers.html',{'data':data})

def ActivaUsers(request):
    if request.method == 'GET':
        user_id = request.GET.get('uid')
        action = request.GET.get('action')

        if action == 'activate':
            # Activate the user
            UserRegistrationModel.objects.filter(id=user_id).update(status='activated')
        elif action == 'delete':
            # Delete the user
            UserRegistrationModel.objects.filter(id=user_id).delete()

    # Fetch all users to display
    data = UserRegistrationModel.objects.all()
    return render(request, 'admins/viewuserregister.html', {'data': data})
