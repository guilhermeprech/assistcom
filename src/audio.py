"""Síntese local em processo separado para não bloquear o ciclo do Tk."""
import subprocess
import sys
from pathlib import Path


def _prioridade_voz(voz):
    idiomas = [
        (idioma.decode('ascii', errors='ignore') if isinstance(idioma, bytes) else idioma)
        .lower().lstrip(bytes(range(32)).decode('ascii')).replace('_', '-')
        for idioma in (voz.languages or [])
    ]
    brasileira = 'pt-br' in idiomas or 'brazil' in voz.name.lower()
    portuguesa = brasileira or any(i == 'pt' or i.startswith('pt-') for i in idiomas)
    if not portuguesa and 'portugu' not in voz.name.lower():
        return 0
    feminina = (getattr(voz, 'gender', None) or '').lower().endswith('female')
    return 1 + brasileira + 2 * feminina


def falar(texto):
    import pyttsx3

    motor = pyttsx3.init()
    try:
        falhas = []
        motor.connect('error', lambda name, exception: falhas.append(exception))
        voz = max(motor.getProperty('voices'), key=_prioridade_voz, default=None)
        if voz is not None and _prioridade_voz(voz):
            motor.setProperty('voice', voz.id)
        motor.say(texto)
        motor.runAndWait()
        if falhas:
            raise RuntimeError('Falha na síntese de áudio.')
    finally:
        motor.stop()


class ReprodutorAudio:
    def __init__(self, iniciar_processo=subprocess.Popen):
        self.iniciar_processo = iniciar_processo
        self.processo = None

    def reproduzir(self, texto):
        self.parar()
        self.processo = self.iniciar_processo(
            [sys.executable, '-m', 'src.audio', texto],
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0,
            cwd=str(Path(__file__).resolve().parent.parent),
        )

    def verificar_erro(self):
        if self.processo is None or self.processo.poll() is None:
            return None
        processo, self.processo = self.processo, None
        processo.communicate()
        if processo.returncode:
            return 'Falha de áudio. A mensagem continua disponível na tela.'
        return None

    def parar(self):
        if self.processo is not None:
            processo, self.processo = self.processo, None
            if processo.poll() is None:
                processo.terminate()
            try:
                processo.communicate(timeout=1)
            except subprocess.TimeoutExpired:
                processo.kill()
                processo.communicate()


if __name__ == '__main__':
    try:
        falar(sys.argv[1])
    except Exception:
        sys.stderr.write('Falha na síntese local de áudio.\n')
        sys.exit(1)
