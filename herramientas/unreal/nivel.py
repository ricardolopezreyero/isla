# RLR · Isla La Encantada — Ricardo López Reyero
# Crea, una sola vez y sin abrir el editor, el nivel vacío donde se arman las fotos. Lo corre abre.sh.
import unreal
_RLR = "Ricardo López Reyero"
ok = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).new_level('/Game/Foto/Lugar', False); print('nivel', ok, unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
