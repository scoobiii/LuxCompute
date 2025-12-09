from src.phasor_runtime.interference_engine import LuxExecutor

def test_simple_constructive():
    lux = {
      "meta":{"format":"LuxIL","version":"0.2"},
      "components":[
        {"type":"emitter","name":"S1","params":{"lambda":850,"phase":0.0,"amplitude":1.0}},
        {"type":"emitter","name":"S2","params":{"lambda":850,"phase":0.0,"amplitude":1.0}},
        {"type":"interfere","a":"S1","b":"S2","out":"OUT1"}
      ]
    }
    res = LuxExecutor(lux).run()
    assert abs(res["outputs"]["OUT1"]["amplitude"] - 2.0) < 1e-6
