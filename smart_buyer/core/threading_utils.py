# smart_buyer/core/threading_utils.py
"""
Threading helper function
"""

import threading

def run_in_thread(fn, *args, **kwargs):
    """Run any function in a separate thread - FIXED VERSION"""
    class ThreadWithResult(threading.Thread):
        def __init__(self, target, args, kwargs):
            super().__init__()
            self.target = target
            self.args = args
            self.kwargs = kwargs
            self.result = None
            self.error = None
        
        def run(self):
            try:
                self.result = self.target(*self.args, **self.kwargs)
            except Exception as e:
                self.error = str(e)
    
    thread = ThreadWithResult(target=fn, args=args, kwargs=kwargs)
    thread.daemon = True
    thread.start()
    thread.join()  # Wait for thread to complete
    
    if thread.error:
        raise Exception(thread.error)
    
    return thread.result
