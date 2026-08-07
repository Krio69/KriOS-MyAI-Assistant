from datetime import datetime


def current_time():

    now = datetime.now()

    return now.strftime("%I:%M %p")


def current_date():

    today = datetime.now()

    return today.strftime("%d %B %Y")