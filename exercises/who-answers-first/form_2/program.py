class Loose:
    def __get__(self, instance, owner):
        return "descriptor"


class Fixed(Loose):
    def __set__(self, instance, value):
        raise AttributeError("read only")


class Thing:
    a = Loose()
    b = Fixed()


thing = Thing()
thing.__dict__.update(a="own", b="own")
print(thing.a, thing.b)
