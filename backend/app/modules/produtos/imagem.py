"""Prepara a foto enviada: confere se é imagem de verdade e guarda sempre como JPEG leve."""
from io import BytesIO

from PIL import Image, ImageOps, UnidentifiedImageError

from app.core.erros import Recusado

MAX_BYTES = 4 * 1024 * 1024  # a Vercel recusa corpo acima de ~4,5 MB
LADO_MAX = 1200
FORMATOS = {"JPEG", "PNG", "WEBP"}

Image.MAX_IMAGE_PIXELS = 40_000_000  # acima disso o Pillow recusa (proteção)


def preparar(dados: bytes) -> bytes:
    if not dados:
        raise Recusado("Arquivo vazio.")
    if len(dados) > MAX_BYTES:
        raise Recusado("Foto grande demais (máximo 4 MB).", 413)
    try:
        img = Image.open(BytesIO(dados))
        if img.format not in FORMATOS:
            raise Recusado("Envie uma foto JPG, PNG ou WEBP.", 415)
        img.load()
    except Recusado:
        raise
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError, ValueError):
        raise Recusado("Esse arquivo não é uma imagem válida.", 415)

    img = ImageOps.exif_transpose(img)  # respeita a rotação do celular
    if img.mode in ("RGBA", "LA", "P"):
        img = img.convert("RGBA")
        fundo = Image.new("RGB", img.size, (255, 255, 255))
        fundo.paste(img, mask=img.getchannel("A"))
        img = fundo
    else:
        img = img.convert("RGB")
    img.thumbnail((LADO_MAX, LADO_MAX))

    saida = BytesIO()
    img.save(saida, "JPEG", quality=85, optimize=True)  # sem EXIF/GPS
    return saida.getvalue()
