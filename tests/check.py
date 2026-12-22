"""從專案根目錄執行，所有測試資料只存在暫存目錄。"""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import main
import storage

with TemporaryDirectory() as folder:
    main.DATA = Path(folder)
    main.save_reading = lambda data: storage.save_reading(data, main.DATA)
    assert storage.find_files(main.DATA) == []
    assert main.statistics([]) == {}
    for payload in [b"bad", b"{}", b"null", b'{"co2_ppm":0,"temperature_c":25,"humidity_pct":55}']:
        main.on_message(None, None, SimpleNamespace(payload=payload, retain=False))
    assert not storage.find_files(main.DATA)
    for value in [799, 900, 1100]:
        main.save_reading(dict(co2_ppm=value, temperature_c=25, humidity_pct=55))
    files = storage.find_files(main.DATA)
    assert len(files) == 1
    with open(files[0], "a") as file:
        file.write("bad,row\n")
    values = storage.read_co2(files[0])
    assert main.statistics(values) == dict(count=3, low=799, high=1100, average=933)
    main.show_daily()
    print("測試通過")
