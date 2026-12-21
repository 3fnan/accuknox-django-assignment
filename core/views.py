from django.http import HttpResponse
from django.db import transaction
from .models import Student, StudentLog
import threading


def question_one(request):

    print("Before saving student")

    Student.objects.create(name="Afnan")

    print("After saving student")

    return HttpResponse(
        "Question 1: Check terminal for execution order."
    )
    

def question_two(request):

    print("Caller thread ID:", threading.get_ident())

    Student.objects.create(name="Thread Test")

    return HttpResponse(
        "Question 2: Check terminal for thread IDs."
    )
    

def question_three(request):

    try:
        with transaction.atomic():

            student = Student.objects.create(
                name="Transaction Test"
            )

            print("Student created")

            print(
                "Logs inside transaction:",
                StudentLog.objects.filter(
                    message="Transaction Test was created"
                ).count()
            )

            raise Exception("Testing rollback")

    except Exception:
        print("Transaction rolled back")

    print(
        "Students after rollback:",
        Student.objects.filter(
            name="Transaction Test"
        ).count()
    )

    print(
        "Logs after rollback:",
        StudentLog.objects.filter(
            message="Transaction Test was created"
        ).count()
    )

    return HttpResponse(
        "Question 3: Check terminal for transaction results."
    )