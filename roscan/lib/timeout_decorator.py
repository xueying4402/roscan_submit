import signal
import sys
sys.path.append("/root/research/roscan/roscan/roscan")
from lib.send_request import RequestSender

class TimeoutError(Exception):
    pass

def timeout(seconds):
    def decorator(func):
        def wrapper(*args, **kwargs):
            def timeout_handler(signum, frame):
                raise TimeoutError("Function timed out.")

            # 
            signal.signal(signal.SIGALRM, timeout_handler)
            signal.alarm(seconds)  # 

            try:
                result = func(*args, **kwargs)  # 
                signal.alarm(0)  # 
                return result
            except TimeoutError:
                print("Function timed out.")
                # 
                raise RuntimeError("runtime error")

        return wrapper

    return decorator



if __name__ == "__main__":
    # ，
    import time

    @timeout(5)  #  5 
    def long_running_function():
        time.sleep(10)
        print("Function completed.")
        return "Result"

    # 
    result = long_running_function()
    if result is not None:
        # 
        print(result)