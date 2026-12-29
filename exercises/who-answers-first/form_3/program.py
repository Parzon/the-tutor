class Account:
    def balance(self):
        return "method"

    @property
    def owner(self):
        return "property"


account = Account()
account.__dict__["balance"] = lambda: "attribute"
account.__dict__["owner"] = "attribute"
print(account.balance(), account.owner)
