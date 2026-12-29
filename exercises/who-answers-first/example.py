class Greeter:
    def hello(self):
        return "from the class"


greeter = Greeter()
greeter.hello = lambda: "from the object"  # a function has __get__ and no __set__
print(greeter.hello())
# prints: from the object
