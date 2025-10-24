import pyrebase

firebaseConfig = {
    "apiKey": "AIzaSyDqJNlncOUUb36CBz9chsXaZcdHZ2iJeus",
    "authDomain": "healthcare-analytics-831f2.firebaseapp.com",
    "databaseURL": "https://healthcare-analytics-831f2-default-rtdb.asia-southeast1.firebasedatabase.app",
    "projectId": "healthcare-analytics-831f2",
    "storageBucket": "healthcare-analytics-831f2.appspot.com",
    "messagingSenderId": "957965791123",
    "appId": "1:957965791123:web:9cce2547ac2708bc708266"
}

firebase = pyrebase.initialize_app(firebaseConfig)
auth = firebase.auth()
db = firebase.database()
storage = firebase.storage()