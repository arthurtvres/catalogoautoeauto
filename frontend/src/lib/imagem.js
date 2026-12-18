// Reduz a foto no navegador antes de enviar (celular tira foto de 5-10 MB).
// Devolve um JPEG de até 1600 px no lado maior.
const LADO_MAX = 1600;
const LIMITE = 3.5 * 1024 * 1024; // abaixo do limite de ~4 MB da API

function carregar(arquivo) {
  if (window.createImageBitmap) {
    return createImageBitmap(arquivo, { imageOrientation: "from-image" });
  }
  return new Promise((ok, falha) => {
    const img = new Image();
    img.onload = () => ok(img);
    img.onerror = falha;
    img.src = URL.createObjectURL(arquivo);
  });
}

const paraBlob = (canvas, qualidade) =>
  new Promise((ok) => canvas.toBlob(ok, "image/jpeg", qualidade));

export async function prepararFoto(arquivo) {
  if (!arquivo || !arquivo.type.startsWith("image/")) {
    throw new Error("Escolha um arquivo de imagem (JPG, PNG ou WEBP).");
  }
  let img;
  try {
    img = await carregar(arquivo);
  } catch {
    throw new Error("Não consegui abrir essa imagem. Tente outra.");
  }
  const escala = Math.min(1, LADO_MAX / Math.max(img.width, img.height));
  const canvas = document.createElement("canvas");
  canvas.width = Math.round(img.width * escala);
  canvas.height = Math.round(img.height * escala);
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = "#fff"; // PNG transparente vira fundo branco
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.drawImage(img, 0, 0, canvas.width, canvas.height);

  for (const q of [0.9, 0.8, 0.7, 0.6]) {
    const blob = await paraBlob(canvas, q);
    if (blob && blob.size <= LIMITE) return blob;
  }
  throw new Error("A foto ficou grande demais. Tente uma imagem menor.");
}
