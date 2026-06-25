# from django.shortcuts import render, redirect
# from .forms import RegisterForm
# from .models import FaceProfile
# from .face_utils import get_face_embedding
# import tempfile
# from django.contrib.auth import (
#     authenticate,
#     login,
#     logout
# )
#
# from django.contrib.auth.decorators import login_required
#
# from .face_utils import (
#     get_face_embedding,
#     compare_embeddings
# )
#
# def home(request):
#     return render(request, 'home.html')
#
#
# def register(request):
#
#     form = RegisterForm()
#
#     if request.method == "POST":
#
#         form = RegisterForm(
#             request.POST,
#             request.FILES
#         )
#
#         if form.is_valid():
#
#             uploaded_image = request.FILES['face_image']
#
#             # Save temporarily
#             with tempfile.NamedTemporaryFile(
#                 delete=False,
#                 suffix='.jpg'
#             ) as temp:
#
#                 for chunk in uploaded_image.chunks():
#                     temp.write(chunk)
#
#                 temp_path = temp.name
#
#             # Generate embedding
#             embedding, error = get_face_embedding(
#                 temp_path
#             )
#
#             # print("Embedding:", embedding)
#             print("Error:", error)
#
#             # Validation failed
#             if error:
#                 return render(
#                     request,
#                     'accounts/register.html',
#                     {
#                         'form': form,
#                         'error': error
#                     }
#                 )
#
#             # Create user
#             user = form.save(
#                 commit=False
#             )
#
#             user.set_password(
#                 form.cleaned_data['password']
#             )
#
#             user.save()
#
#             # Create face profile
#             profile = FaceProfile.objects.create(
#                 user=user,
#                 face_image=uploaded_image,
#                 face_embedding=embedding
#             )
#
#             print(
#                 "Saved Embedding Length:",
#                 len(profile.face_embedding)
#             )
#
#             return redirect('home')
#
#     return render(
#         request,
#         'accounts/register.html',
#         {
#             'form': form
#         }
#     )
#
# def user_login(request):
#
#     if request.method == "POST":
#
#         username = request.POST.get(
#             'username'
#         )
#
#         password = request.POST.get(
#             'password'
#         )
#
#         user = authenticate(
#             request,
#             username=username,
#             password=password
#         )
#
#         if user:
#
#             login(
#                 request,
#                 user
#             )
#
#             return redirect(
#                 'dashboard'
#             )
#
#         return render(
#             request,
#             'accounts/login.html',
#             {
#                 'error':
#                 'Invalid Credentials'
#             }
#         )
#
#     return render(
#         request,
#         'accounts/login.html'
#     )
# def face_login(request):
#
#     if request.method == "POST":
#
#         uploaded_image = request.FILES[
#             'face_image'
#         ]
#
#         with tempfile.NamedTemporaryFile(
#             delete=False,
#             suffix='.jpg'
#         ) as temp:
#
#             for chunk in uploaded_image.chunks():
#                 temp.write(chunk)
#
#             temp_path = temp.name
#
#         embedding, error = get_face_embedding(
#             temp_path
#         )
#
#         if error:
#
#             return render(
#                 request,
#                 'accounts/face_login.html',
#                 {
#                     'error': error
#                 }
#             )
#
#         profiles = FaceProfile.objects.all()
#
#         best_user = None
#         best_score = 0
#
#         for profile in profiles:
#
#             if not profile.face_embedding:
#                 continue
#
#             match, score = compare_embeddings(
#                 profile.face_embedding,
#                 embedding
#             )
#
#             print(
#                 profile.user.username,
#                 score
#             )
#
#             if score > best_score:
#
#                 best_score = score
#                 best_user = profile.user
#
#         print(
#             "Best Score:",
#             best_score
#         )
#
#         if best_user and best_score >= 0.70:
#
#             login(
#                 request,
#                 best_user
#             )
#
#             return redirect(
#                 'dashboard'
#             )
#
#         return render(
#             request,
#             'accounts/face_login.html',
#             {
#                 'error':
#                 'Face Not Recognized'
#             }
#         )
#
#     return render(
#         request,
#         'accounts/face_login.html'
#     )
# @login_required
# def dashboard(request):
#
#     return render(
#         request,
#         'accounts/dashboard.html'
#     )
# def user_logout(request):
#
#     logout(request)
#
#     return redirect(
#         'login'
#     )
from django.shortcuts import render, redirect
from django.contrib.auth import (
    authenticate,
    login,
    logout
)
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import check_password
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone

import tempfile

from .forms import RegisterForm
from .models import (
    FaceProfile,
    RegistrationAdmin
)

from .face_utils import (
    get_face_embedding,
    compare_embeddings
)

from .utils import generate_otp


def home(request):
    return render(request, "home.html")


def admin_registration_access(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        admin = RegistrationAdmin.objects.filter(
            username=username,
            is_active=True
        ).first()

        if not admin:
            return render(
                request,
                "accounts/admin_access.html",
                {
                    "error": "Invalid Credentials"
                }
            )

        if not check_password(
                password,
                admin.password
        ):
            return render(
                request,
                "accounts/admin_access.html",
                {
                    "error": "Invalid Credentials"
                }
            )

        otp = generate_otp()

        request.session["registration_otp"] = otp
        request.session["otp_created_at"] = (
            timezone.now().timestamp()
        )
        request.session["registration_admin"] = (
            admin.id
        )

        send_mail(
            "Registration OTP",
            f"Your OTP is : {otp}",
            settings.EMAIL_HOST_USER,
            [admin.email],
            fail_silently=False
        )

        return redirect(
            "verify_registration_otp"
        )

    return render(
        request,
        "accounts/admin_access.html"
    )


def verify_registration_otp(request):

    if request.method == "POST":

        otp = request.POST.get("otp")

        session_otp = request.session.get(
            "registration_otp"
        )

        created = request.session.get(
            "otp_created_at"
        )

        if not created:
            return redirect(
                "admin_registration_access"
            )

        now = timezone.now().timestamp()

        # OTP expires after 5 minutes
        if now - created > 300:

            request.session.pop(
                "registration_otp",
                None
            )

            request.session.pop(
                "otp_created_at",
                None
            )

            return render(
                request,
                "accounts/verify_otp.html",
                {
                    "error": "OTP Expired"
                }
            )

        if otp == session_otp:

            request.session[
                "registration_allowed"
            ] = True

            request.session.pop(
                "registration_otp",
                None
            )

            request.session.pop(
                "otp_created_at",
                None
            )

            return redirect(
                "register"
            )

        return render(
            request,
            "accounts/verify_otp.html",
            {
                "error": "Invalid OTP"
            }
        )

    return render(
        request,
        "accounts/verify_otp.html"
    )


def register(request):

    if not request.session.get(
            "registration_allowed"
    ):
        return redirect(
            "admin_registration_access"
        )

    form = RegisterForm()

    if request.method == "POST":

        form = RegisterForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            uploaded_image = request.FILES[
                "face_image"
            ]

            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".jpg"
            ) as temp:

                for chunk in uploaded_image.chunks():
                    temp.write(chunk)

                temp_path = temp.name

            embedding, error = (
                get_face_embedding(
                    temp_path
                )
            )

            if error:

                return render(
                    request,
                    "accounts/register.html",
                    {
                        "form": form,
                        "error": error
                    }
                )

            user = form.save(
                commit=False
            )

            user.set_password(
                form.cleaned_data["password"]
            )

            user.save()

            profile = FaceProfile.objects.create(
                user=user,
                face_image=uploaded_image,
                face_embedding=embedding
            )

            print(
                "Saved Embedding Length:",
                len(profile.face_embedding)
            )

            request.session.pop(
                "registration_allowed",
                None
            )

            return redirect("home")

    return render(
        request,
        "accounts/register.html",
        {
            "form": form
        }
    )


def user_login(request):

    if request.method == "POST":

        username = request.POST.get(
            "username"
        )

        password = request.POST.get(
            "password"
        )

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user:

            login(
                request,
                user
            )

            return redirect(
                "dashboard"
            )

        return render(
            request,
            "accounts/login.html",
            {
                "error":
                "Invalid Credentials"
            }
        )

    return render(
        request,
        "accounts/login.html"
    )


def face_login(request):

    if request.method == "POST":

        uploaded_image = request.FILES[
            "face_image"
        ]

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".jpg"
        ) as temp:

            for chunk in uploaded_image.chunks():
                temp.write(chunk)

            temp_path = temp.name

        embedding, error = (
            get_face_embedding(
                temp_path
            )
        )

        if error:

            return render(
                request,
                "accounts/face_login.html",
                {
                    "error": error
                }
            )

        profiles = FaceProfile.objects.all()

        best_user = None
        best_score = 0

        for profile in profiles:

            if not profile.face_embedding:
                continue

            match, score = (
                compare_embeddings(
                    profile.face_embedding,
                    embedding
                )
            )

            print(
                profile.user.username,
                score
            )

            if score > best_score:
                best_score = score
                best_user = profile.user

        print(
            "Best Score:",
            best_score
        )

        if (
                best_user and
                best_score >= 0.70
        ):

            login(
                request,
                best_user
            )

            return redirect(
                "dashboard"
            )

        return render(
            request,
            "accounts/face_login.html",
            {
                "error":
                "Face Not Recognized"
            }
        )

    return render(
        request,
        "accounts/face_login.html"
    )


@login_required
def dashboard(request):
    return render(
        request,
        "accounts/dashboard.html"
    )


def user_logout(request):

    logout(request)

    return redirect(
        "login"
    )