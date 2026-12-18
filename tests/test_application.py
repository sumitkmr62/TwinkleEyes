from twinkleeyes.__main__ import main


def test_application_starts_successfully(capsys):
    main()

    captured = capsys.readouterr()

    assert "TwinkleEyes Data Engineering Platform" in captured.out
    assert "Application initialized successfully." in captured.out
