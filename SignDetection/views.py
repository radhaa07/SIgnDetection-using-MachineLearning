from django.shortcuts import render, redirect
from django.core.mail import send_mail
from django.views.decorators import gzip
from django.urls import reverse
from django.http import StreamingHttpResponse, HttpResponseRedirect, JsonResponse, HttpResponseServerError
import cv2
import numpy as np
from cvzone.HandTrackingModule import HandDetector
from cvzone.ClassificationModule import Classifier
import math

cascade_path = 'haarcascade_frontalface_default.xml'
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + cascade_path)
video_capture = cv2.VideoCapture(0)

def detection():
    offset = 20
    imgSize = 300
    video_capture = cv2.VideoCapture(0)
    labels = ["0", "1", "2", "3", "4", "5", "6", "7", "8","9","A","B","C","D","E","F","G","H","Hii","I","I Love You","J","K",
              "L","M","N","No","O","P","Q","R","S","T","Thank You","U","V","W","X","Y","Yes","Z"]


    detector = HandDetector(maxHands=2)
    classifier = Classifier('SignDetection/model/signdetection.h5',
                            'SignDetection/model/labels.txt')
    while True:
        ret, frame = video_capture.read()
        if not ret:
            raise RuntimeError("Failed to capture image")

        imgOutput = frame.copy()
        hands, img = detector.findHands(frame)

        if len(hands) == 1:
            hand = hands[0]
            x, y, w, h = hand['bbox']
            imgWhite = np.ones((imgSize, imgSize, 3), np.uint8) * 255

            imgCrop = img[y - offset:y + h + offset, x - offset:x + w + offset]

            aspectRatio = h / w
            if aspectRatio > 1:
                k = imgSize / h
                wCal = math.ceil(k * w)
                imgResize = cv2.resize(imgCrop, (wCal, imgSize))
                wGap = math.ceil((imgSize - wCal) / 2)
                imgWhite[:, wGap: wCal + wGap] = imgResize
            else:
                k = imgSize / w
                hCal = math.ceil(k * h)
                imgResize = cv2.resize(imgCrop, (imgSize, hCal))
                hGap = math.ceil((imgSize - hCal) / 2)
                imgWhite[hGap: hCal + hGap, :] = imgResize

            prediction, index = classifier.getPrediction(imgWhite, draw=False)
            print(prediction, index)


            cv2.rectangle(imgOutput, (x - offset, y - offset - 70), (x - offset + 400, y - offset + 60 - 50),
                          (0, 255, 0), cv2.FILLED)
            cv2.putText(imgOutput, labels[index], (x, y - 30), cv2.FONT_HERSHEY_COMPLEX, 2, (0, 0, 0), 2)
            cv2.rectangle(imgOutput, (x - offset, y - offset), (x + w + offset, y + h + offset), (0, 255, 0), 4)

        elif len(hands) == 2:
            # Detecting double-handed signs
            x1, y1, w1, h1 = hands[0]['bbox']
            x2, y2, w2, h2 = hands[1]['bbox']
            x = min(x1, x2)
            y = min(y1, y2)
            w = max(x1 + w1, x2 + w2) - x
            h = max(y1 + h1, y2 + h2) - y

            imgWhite = np.ones((imgSize, imgSize, 3), np.uint8) * 255
            imgCrop = img[y - offset:y + h + offset, x - offset:x + w + offset]

            aspectRatio = h / w
            if aspectRatio > 1:
                k = imgSize / h
                wCal = math.ceil(k * w)
                imgResize = cv2.resize(imgCrop, (wCal, imgSize))
                wGap = math.ceil((imgSize - wCal) / 2)
                imgWhite[:, wGap: wCal + wGap] = imgResize
            else:
                k = imgSize / w
                hCal = math.ceil(k * h)
                imgResize = cv2.resize(imgCrop, (imgSize, hCal))
                hGap = math.ceil((imgSize - hCal) / 2)
                imgWhite[hGap: hCal + hGap, :] = imgResize

            prediction, index = classifier.getPrediction(imgWhite, draw=False)
            print(prediction, index)

            cv2.rectangle(imgOutput, (x - offset, y - offset - 70), (x - offset + 400, y - offset + 60 - 50),
                          (0, 255, 0), cv2.FILLED)
            cv2.putText(imgOutput, labels[index], (x, y - 30), cv2.FONT_HERSHEY_COMPLEX, 2, (0, 0, 0), 2)
            cv2.rectangle(imgOutput, (x - offset, y - offset), (x + w + offset, y + h + offset), (0, 255, 0), 4)

        if cv2.waitKey(10) & 0xFF == ord('q'):
            video_capture.release()
        _, jpeg = cv2.imencode('.jpg', imgOutput)
        yield (b'--frame\r\n' b'Content-Type: image/jpeg\r\n\r\n' + jpeg.tobytes() + b'\r\n')


@gzip.gzip_page
def live_feed(request):
    try:
        return StreamingHttpResponse(detection(), content_type="multipart/x-mixed-replace;boundary=frame")
    except Exception as e:
        print("Error:", e)
        return HttpResponseServerError("Internal Server Error")


def release_video(request):
    global video_capture
    video_capture.release()
    return redirect("/")


def signdetector(request):
    return render(request, "detect.html")



def home(request):
    return render(request, "home.html")
    #return HttpResponse("response")


def about(request):
    return render(request, "about.html")


def detect(request):
    return render(request, "detect.html")

def help(request):
    return render(request, "help.html")


def contact(request):
    return render(request, "contact.html")


def learnsigns(request):
    return render(request, "learnsigns.html")

def alert_view(request):
    return render(request, 'alert.html')


def mail(request):
    if request.method == 'POST':
        message = request.POST['message']
        email = request.POST['email']
        subject = request.POST['type']
        name = request.POST['name']

        email_sent=send_mail(subject+' from :'+name + " Email ID:" + email, message, email,
                  ['mayankudapurkar@gmail.com', 'radhawaghmare498@gmail.com'], fail_silently=False)

        if email_sent:
            return HttpResponseRedirect('alert')
        #return redirect("/")


