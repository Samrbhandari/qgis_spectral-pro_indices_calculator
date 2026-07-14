"""
Spectral Indices Pro Plugin for QGIS
"""

from qgis.PyQt.QtWidgets import QAction
from qgis.PyQt.QtGui import QIcon
import os


def classFactory(iface):
    return SpectralProPlugin(iface)


class SpectralProPlugin:

    def __init__(self, iface):
        self.iface = iface
        self.plugin_dir = os.path.dirname(__file__)
        self.actions = []
        self.menu = 'Spectral Indices Pro'
        self.dialog = None

    def add_action(self, text, callback, parent=None):
        icon_path = os.path.join(self.plugin_dir, 'icon.png')
        icon = QIcon(icon_path) if os.path.exists(icon_path) else QIcon()
        action = QAction(icon, text, parent)
        action.triggered.connect(callback)
        self.iface.addToolBarIcon(action)
        self.iface.addPluginToMenu(self.menu, action)
        self.actions.append(action)
        return action

    def initGui(self):
        self.add_action(
            text='Spectral Indices Pro (50+ Indices)',
            callback=self.run,
            parent=self.iface.mainWindow()
        )

    def unload(self):
        for action in self.actions:
            self.iface.removePluginMenu(self.menu, action)
            self.iface.removeToolBarIcon(action)

    def run(self):
        from .dialog import SpectralProDialog
        self.dialog = SpectralProDialog(self.iface)
        self.dialog.show()
        self.dialog.exec_()
