from the_tutor.__main__ import main


def test_running_without_arguments_shows_the_help(capsys):
    assert main([]) == 0
    assert "usage: the_tutor" in capsys.readouterr().out
