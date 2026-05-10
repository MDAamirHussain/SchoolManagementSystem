import json

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render, reverse
from django.views.decorators.csrf import csrf_exempt

from .models import Attendance, Session, Subject


# Login Page
def login_page(request):

    if request.user.is_authenticated:

        if request.user.user_type == '1':
            return redirect(reverse("admin_home"))

        elif request.user.user_type == '2':
            return redirect(reverse("staff_home"))

        else:
            return redirect(reverse("student_home"))

    return render(request, 'main_app/login.html')


# Login Function
def doLogin(request, **kwargs):

    if request.method != 'POST':
        return HttpResponse("<h4>Denied</h4>")

    # Authenticate User
    user = authenticate(
        request,
        username=request.POST.get('email'),
        password=request.POST.get('password')
    )

    if user is not None:

        login(request, user)

        # Remember Me Functionality
        remember_me = request.POST.get('remember')

        if remember_me:
            # 30 Days
            request.session.set_expiry(30 * 24 * 60 * 60)
        else:
            # Browser Session
            request.session.set_expiry(0)

        # Redirect Based On User Type
        if user.user_type == '1':
            return redirect(reverse("admin_home"))

        elif user.user_type == '2':
            return redirect(reverse("staff_home"))

        elif user.user_type == '3':
            return redirect(reverse("student_home"))

        else:
            messages.error(request, "Invalid user type")
            return redirect("/")

    else:
        messages.error(request, "Invalid Email or Password")
        return redirect("/")


# Logout
def logout_user(request):

    logout(request)

    return redirect("/")


# Attendance API
@csrf_exempt
def get_attendance(request):

    subject_id = request.POST.get('subject')
    session_id = request.POST.get('session')

    try:

        subject = get_object_or_404(Subject, id=subject_id)
        session = get_object_or_404(Session, id=session_id)

        attendance = Attendance.objects.filter(
            subject=subject,
            session=session
        )

        attendance_list = []

        for attd in attendance:

            data = {
                "id": attd.id,
                "attendance_date": str(attd.date),
                "session": attd.session.id
            }

            attendance_list.append(data)

        return JsonResponse(json.dumps(attendance_list), safe=False)

    except Exception:
        return JsonResponse([], safe=False)


# Firebase Service Worker
def showFirebaseJS(request):

    data = """
    importScripts('https://www.gstatic.com/firebasejs/7.22.1/firebase-app.js');
    importScripts('https://www.gstatic.com/firebasejs/7.22.1/firebase-messaging.js');

    firebase.initializeApp({
        apiKey: "YOUR_API_KEY",
        authDomain: "YOUR_PROJECT.firebaseapp.com",
        databaseURL: "https://YOUR_PROJECT.firebaseio.com",
        projectId: "YOUR_PROJECT",
        storageBucket: "YOUR_PROJECT.appspot.com",
        messagingSenderId: "YOUR_SENDER_ID",
        appId: "YOUR_APP_ID"
    });

    const messaging = firebase.messaging();

    messaging.setBackgroundMessageHandler(function (payload) {

        const notification = JSON.parse(payload);

        const notificationOption = {
            body: notification.body,
            icon: notification.icon
        };

        return self.registration.showNotification(
            payload.notification.title,
            notificationOption
        );
    });
    """

    return HttpResponse(
        data,
        content_type='application/javascript'
    )