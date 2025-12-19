'''


'''
import sys
sys.path.append("/root/research/roscan/roscan/roscan")
from lib.send_request import RequestSender


class UnionFind:
    def __init__(self, n):
        self.sets = [set([str(i)]) for i in range(1, n+1)]

    def find(self, x):
        for i, s in enumerate(self.sets):
            if x in s:
                return i

    def union(self, x, y):
        root_x = self.find(x)
        root_y = self.find(y)

        if root_x == root_y:
            return
        
        if root_x == None or root_y == None:
            RequestSender.invoke_warn(f"error union:: issue number: {x} {y}")
            return

        self.sets[root_x] |= self.sets[root_y]
        del self.sets[root_y]
        
    def get_set(self, x):
        root_x = self.find(x)
        return self.sets[root_x]