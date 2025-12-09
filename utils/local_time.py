from pytz import timezone
from datetime import datetime

IST = timezone("Asia/Kolkata")

def ist_now()-> datetime:
    """
    Returns IST timestamp.

    format: yyyy-mm-dd hh:mm:ss.sssss+05.30

    dtype: datetime.datetime
    """
    return datetime.now(IST)

def ist_today():
    """
    Returns date in India.

    format: dd-mm-yyyy.

    dtype: .
    """
    return ist_now().date()

def ist_d_m_y(format: str= "%d-%m-%Y"):
    """
    Returns date in India.

    format: dd-mm-yyyy.

    dtype: str.
    """
    return ist_now().date().strftime(format)

def ist_time_():
    """
    Returns time in India 12-hour format.

    format: dd-mm-yyyy.

    dtype: str.
    """
    return ist_now().time()

def ist_time(format: str = "%I:%M %p") -> str:
    """
    Returns time in India 12-hour format.

    format: dd-mm-yyyy.

    dtype: str.
    """
    return ist_now().time().strftime(format)
    


# print(f"{ist_now()},{type(ist_now())=}")
# print(f"{ist_today()},{type(ist_today())=}")
# print(f"{ist_d_m_y()},{type(ist_d_m_y())=}")
# print(f"{ist_time()},{type(ist_time())=}")
# print(f"{ist_time_()},{type(ist_time_())=}")
# print(f"{ist_time("%H:%M")},{type(ist_time())=}")