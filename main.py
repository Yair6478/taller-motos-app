from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.webview import WebView
import os

class WebApp(App):
    def build(self):
        webview = WebView(url=os.path.join(self.user_data_dir, 'index.html'))
        return webview

if __name__ == '__main__':
    WebApp().run()