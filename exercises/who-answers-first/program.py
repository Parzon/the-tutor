class Once:
    def __get__(self, instance, owner):
        return "class"


class Box:
    guarded = property(lambda self: "class")
    once = Once()


box = Box()
box.__dict__["guarded"] = "instance"
box.__dict__["once"] = "instance"
print(box.guarded, box.once)
