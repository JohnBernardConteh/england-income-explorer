from streamlit.testing.v1 import AppTest
app = AppTest.from_file("app.py").run(timeout=25)
for i in [1,2,4,5,0,3]:
    app.button(key=f"nav{i}").click().run()
    assert not app.exception and app.session_state["page"]==i
for scope in ["All recorded","Positive only"]:
    app.radio[0].set_value(scope).run()
    for dim in ["Age band","Education"]:
        app.selectbox[0].select(dim).run()
        for item in app.selectbox[1].options:
            app.selectbox[1].select(item).run()
            assert not app.exception
        for chart in app.selectbox[2].options:
            app.selectbox[2].select(chart).run()
            assert not app.exception
print("Six pages, filters and charts passed")

