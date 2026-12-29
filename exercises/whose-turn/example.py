class Store:
    def save(self):
        return "saved"


class Logged(Store):
    def save(self):
        return "logged, " + super().save()


class Counted(Store):
    def save(self):
        return "counted, " + super().save()


class Both(Counted, Logged):
    pass


print(Both().save())
# prints: counted, logged, saved
