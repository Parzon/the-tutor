class Root:
    def names(self):
        return ["Root"]


class A(Root):
    def names(self):
        return ["A"] + super().names()


class B(Root):
    def names(self):
        return ["B"] + super().names()


class C(Root):
    def names(self):
        return ["C"] + super().names()


class All(C, A, B):
    def names(self):
        return ["All"] + super().names()


print(*All().names())
