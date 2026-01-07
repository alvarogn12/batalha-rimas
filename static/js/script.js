async function enviar() {
  const nome = document.getElementById("nome").value || "Anônimo";
  const rhyme = document.getElementById("rima").value;
  const ai = document.getElementById("ai");

  if (!rhyme) return;

  ai.textContent = "🎧 IA pensando...";

  const battle = await fetch("/battle", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ rhyme, nome, pontuacao: 0 })
  });

  const data = await battle.json();
  ai.textContent = data.ai_rhyme;

  const pontos = rhyme.split(" ").length;

  await fetch("/ranking", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ nome, pontuacao: pontos, rhyme })
  });

  location.reload();
}
