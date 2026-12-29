class Engine:
    def start(self):
        return "Engine"


class Audio(Engine):
    def start(self):
        return "Audio " + super().start()


class Video(Engine):
    def start(self):
        return "Video " + super().start()


class Player(Video, Audio):
    def start(self):
        return "Player " + super().start()


print(Player().start())
