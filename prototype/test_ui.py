"""Offscreen smoke checks for all sixteen actual Qt screens and key actions."""
import os, unittest
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from PyQt5.QtWidgets import QApplication,QComboBox,QSlider,QTableWidget,QPushButton,QSpinBox,QLineEdit
from app import Window, NAV
from engine import Career
from data_pack import example_pack,parse_pack,start_career
class UITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.app=QApplication.instance() or QApplication([])
    def test_capture_shared_world(self):
        directory=os.environ.get('FUTAVIX_CAPTURE_DIR')
        if directory:
            from capture_world import main
            main(directory)
    def test_imported_league_navigation(self):
        s=start_career(parse_pack(example_pack()), "fx-demo-club-2");w=Window(s);w.show()
        for _ in range(6):w.s.simulate()
        w.s.next_season()
        for i in range(len(NAV)):
            w.show_page(i);self.app.processEvents();self.assertFalse(w.grab().isNull())
        self.assertEqual(w.club_label.text(),"SILVERPORT")
        w.close()
    def test_management_actions(self):
        w=Window(Career());w.show();w.show_page(12);self.app.processEvents()
        p=w.s.players[0]
        w.content.parentWidget().findChild(QSpinBox).setValue(5)
        next(b for b in w.content.parentWidget().findChildren(QPushButton) if b.text()=='Submit renewal').click()
        self.assertEqual(p.contract_years,5)
        w.show_page(5);self.app.processEvents()
        w.content.parentWidget().findChild(QComboBox).setCurrentIndex(1);self.app.processEvents()
        target=w.s.rivals[next(iter(w.s.rivals))][12]
        w.content.parentWidget().findChild(QTableWidget).selectRow(12)
        next(b for b in w.content.parentWidget().findChildren(QPushButton) if b.text()=='Sign selected player').click()
        self.assertIn(target,w.s.players)
        w.show_page(13);self.app.processEvents()
        next(b for b in w.content.parentWidget().findChildren(QPushButton) if b.text()=='Recovery session').click()
        self.assertEqual(w.s.sessions,1);w.close()
    def test_navigation_and_actions(self):
        w=Window(Career());w.show()
        for i in range(len(NAV)):
            w.show_page(i);self.app.processEvents();self.assertTrue(w.buttons[i].isChecked())
            self.assertFalse(w.grab().isNull())
        w.show_page(2);self.app.processEvents()
        w.content.parentWidget().findChild(QComboBox).setCurrentText('4-4-2')
        w.content.parentWidget().findChildren(QSlider)[0].setValue(90)
        self.assertEqual(w.s.formation,'4-4-2');self.assertEqual(w.s.press,90)
        w.play();self.assertEqual(len(w.s.history),1)
        w.show_page(5);self.app.processEvents()
        w.content.parentWidget().findChild(QTableWidget).selectRow(0)
        next(b for b in w.content.parentWidget().findChildren(QPushButton) if b.text()=='Sign selected player').click()
        self.assertEqual(len(w.s.players),17)
        w.show_page(9);self.app.processEvents()
        w.content.parentWidget().findChild(QComboBox).setCurrentIndex(1)
        self.app.processEvents();self.assertEqual(w.content.parentWidget().findChild(QTableWidget).rowCount(),56)
        w.show_page(1);self.app.processEvents()
        w.content.parentWidget().findChild(QTableWidget).selectRow(14)
        w.content.parentWidget().findChild(QComboBox).setCurrentIndex(9)
        next(b for b in w.content.parentWidget().findChildren(QPushButton) if b.text()=='Swap with selected slot').click()
        self.assertEqual(w.s.players[9].position,'ST')
        w.close()
if __name__=='__main__':unittest.main()
