"""Capture the shared-world UI with seven wholly fictional test leagues."""
import sys
from pathlib import Path
from PyQt5.QtWidgets import QApplication
from app import Window, STYLE
from data_pack import example_pack, parse_pack, start_world_career


def main(directory):
    app=QApplication.instance() or QApplication([]);app.setStyle('Fusion');app.setStyleSheet(STYLE)
    packs=[]
    for index in range(7):
        raw=example_pack()
        raw['league']=f'FUTAVIX Demo League {index+1}'
        for club in raw['clubs']:
            club['id']=f'league-{index}:'+club['id']
            club['name']=f"{club['name']} {index+1}"
            for player in club['players']:player['id']=f'league-{index}:'+player['id']
        packs.append(parse_pack(raw))
    career=start_world_career(packs,packs[0]['league'],packs[0]['clubs'][0]['id'])
    for _ in range(6):career.simulate()
    career.next_season()
    for _ in range(2):career.simulate()
    window=Window(career);window.show()
    directory=Path(directory);directory.mkdir(parents=True,exist_ok=True)
    for index,name in ((4,'world-league'),(9,'world-fixtures'),(5,'world-transfers'),(8,'world-career')):
        window.show_page(index);app.processEvents()
        if name in ('world-league','world-fixtures'):
            from PyQt5.QtWidgets import QComboBox
            window.content.parentWidget().findChild(QComboBox).setCurrentIndex(2)
            app.processEvents()
        if not window.grab().save(str(directory/(name+'.png'))):raise RuntimeError('Screenshot failed: '+name)
    window.close()


if __name__=='__main__':main(sys.argv[1])
