"""Synthetic Windows install tests. No actual game profile or screenshot files needed."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

with patch.object(sys,'argv',['server.py','test-empty','--test','no-logs']):
    import server as app

class Portability(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base=Path(tmp.name)
        self.steam=self.base/'Steam client'
        self.library=self.base/'Custom library'
        self.steamGame=self.library/'steamapps'/'common'/'Custom EFT'
        self.launcher=self.base/'Games'/'Launcher EFT'
        self.docs=self.base/'Redirected Documents'
        self.shots=self.docs/'Escape from Tarkov'/'Screenshots'
        self.shots.mkdir(parents=True)
        (self.steam/'steamapps').mkdir(parents=True)
        (self.library/'steamapps').mkdir(parents=True)
        library=str(self.library).replace('\\','\\\\')
        (self.steam/'steamapps/libraryfolders.vdf').write_text('"libraryfolders" { "1" { "path" "'+library+'" } }',encoding='utf8')
        (self.library/'steamapps/appmanifest_3932890.acf').write_text('"installdir" "Custom EFT"')
        self.first=self.steamGame/'build'/'Logs'
        self.second=self.launcher/'Logs'
        for i,(logs,scene) in enumerate([(self.first,'customs'),(self.second,'lighthouse')]):
            session=logs/'log_2026.01.01'
            session.mkdir(parents=True)
            f=session/'application_000.log'
            f.write_text('2026-01-01 00:00:00.000|Session mode: Pve\n2026-01-01 00:00:01.000|Scene preset path: maps/'+scene+'_preset.bundle\n')
            os.utime(f,(100+i,100+i))
            (session/'push-notifications_000.log').write_text('2026-01-01 00:00:02.000|{"message":{"type":10,"templateId":"6afff81825e7cd0e1237ec0b description","dt":123}}')
        (self.shots/'game_shot_12.5, 3, -8_0, 0.70710678, 0, 0.70710678_0.png').touch()
        for attr,value in dict(TEST=False,CONFIG=self.base/'config.json',explicit_shots=None,settings={},logs=None,
            logstamp=None,events={},state=dict(app.state),folder=self.shots,images=None,paths=[],typical_logs=[],
            shot_paths=[],default_shots=self.shots).items():
            ctx=patch.object(app,attr,value)
            ctx.start()
            self.addCleanup(ctx.stop)
        for attr,value in [('fixed_drives',[]),('registry_paths',([self.steam],[self.launcher])),
                           ('screenshot_locations',[('Empty',self.base),('Redirected',self.shots)])]:
            ctx=patch.object(app,attr,return_value=value)
            ctx.start()
            self.addCleanup(ctx.stop)

    def test_discovery(self):
        app.configure({})
        self.assertIn(self.first,app.paths)
        self.assertEqual(app.logs,self.second)
        self.assertEqual(app.folder,self.shots)
        self.assertEqual(app.state['raid'][1],'lighthouse')
        self.assertEqual(app.state['shots'][0][1:4],[12.5,-8,3])
        self.assertAlmostEqual(app.state['shots'][0][-1],90,places=4)
        app.import_session(self.second/'log_2026.01.01')
        self.assertEqual(list(app.events.values()),[[123,'Active']])
        (self.first/'log_2026.01.01/application_000.log').touch()
        app.check_sources()
        self.assertEqual(app.logs,self.first)
        self.assertEqual(app.state['raid'][1],'customs')
        self.assertFalse(app.events)

    def test_manual(self):
        for pick in [self.library,self.steamGame,self.steamGame/'build',self.first,self.first/'log_2026.01.01']:
            app.configure({'logs':str(pick),'shots':str(self.docs)})
            app.check_sources()
            self.assertEqual(app.logs,self.first)
            self.assertEqual(app.folder,self.shots)
        app.configure({'logs':str(self.launcher)})
        self.assertEqual(app.logs,self.second)
        self.assertIsNone(app.parse('steam_1234.jpg'))
        self.assertIsNone(app.parse('test_nan,0,1_0,0,0,1_now.png'))
        self.assertIsNone(app.parse('test_3,0,1_0,0,0,0_now.png'))

if __name__=='__main__':unittest.main()
