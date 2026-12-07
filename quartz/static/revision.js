// Page « Révision » : mode quiz aléatoire.
// Simples variables JavaScript : rien n'est enregistré (on repart de zéro à chaque visite).
// Le script lit les cartes déjà présentes dans la page (générées par scripts/prepare.py).
// Site protégé : la page n'existe qu'après saisie du mot de passe. Le module de chiffrement
// envoie alors l'événement « render » : on démarre à ce moment-là (une seule fois).
(function () {
  "use strict"
  function start() {
  var tools = document.getElementById("revision-tools")
  var deck = document.getElementById("revision-deck")
  if (!tools || !deck || tools.getAttribute("data-ready")) return
  tools.setAttribute("data-ready", "1")

  var cards = Array.prototype.slice.call(deck.querySelectorAll(".flashcard"))
  var quiz = document.getElementById("rv-quiz")
  var stage = document.getElementById("rv-stage")
  var btnStart = document.getElementById("rv-start")
  var btnFlipAll = document.getElementById("rv-flipall")
  var btnKnow = document.getElementById("rv-know")
  var btnAgain = document.getElementById("rv-again")
  var btnStop = document.getElementById("rv-stop")
  var answerButtons = btnKnow.parentNode
  var elPos = document.getElementById("rv-pos")
  var elCount = document.getElementById("rv-count")
  var elOk = document.getElementById("rv-ok")
  var elKo = document.getElementById("rv-ko")

  var order = []
  var pos = 0
  var ok = 0
  var ko = 0
  var allFlipped = false

  function shuffle(list) {
    for (var i = list.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1))
      var tmp = list[i]
      list[i] = list[j]
      list[j] = tmp
    }
    return list
  }

  function updateCounters() {
    elPos.textContent = String(Math.min(pos + 1, order.length))
    elCount.textContent = String(order.length)
    elOk.textContent = String(ok)
    elKo.textContent = String(ko)
  }

  function showCurrent() {
    stage.textContent = ""
    if (pos >= order.length) {
      answerButtons.hidden = true
      var end = document.createElement("div")
      end.className = "quiz-end"
      var title = document.createElement("p")
      title.className = "quiz-end-title"
      title.textContent = "Quiz terminé !"
      var detail = document.createElement("p")
      detail.textContent = ok + " carte(s) sue(s) du premier coup ou après révision, " + ko + " fois « à revoir »."
      var again = document.createElement("button")
      again.type = "button"
      again.className = "rv-btn rv-primary"
      again.textContent = "🎲 Recommencer"
      again.addEventListener("click", start)
      end.appendChild(title)
      end.appendChild(detail)
      end.appendChild(again)
      stage.appendChild(end)
      updateCounters()
      return
    }
    answerButtons.hidden = false
    var card = order[pos].cloneNode(true)
    var toggle = card.querySelector("input")
    if (toggle) toggle.checked = false
    var source = card.getAttribute("data-source")
    if (source) {
      var from = document.createElement("p")
      from.className = "quiz-source"
      from.textContent = "Tirée de : " + source
      stage.appendChild(from)
    }
    stage.appendChild(card)
    updateCounters()
  }

  function start() {
    order = shuffle(cards.slice())
    pos = 0
    ok = 0
    ko = 0
    quiz.hidden = false
    deck.hidden = true
    btnStart.textContent = "🎲 Nouveau tirage"
    showCurrent()
    quiz.scrollIntoView({ behavior: "smooth", block: "start" })
  }

  function stop() {
    quiz.hidden = true
    deck.hidden = false
    btnStart.textContent = "🎲 Quiz aléatoire"
  }

  btnStart.addEventListener("click", start)
  btnStop.addEventListener("click", stop)
  btnKnow.addEventListener("click", function () {
    ok++
    pos++
    showCurrent()
  })
  btnAgain.addEventListener("click", function () {
    ko++
    // la carte revient à la fin de la file, pour la revoir avant la fin du quiz
    order.push(order[pos])
    pos++
    showCurrent()
  })
  btnFlipAll.addEventListener("click", function () {
    allFlipped = !allFlipped
    cards.forEach(function (card) {
      var toggle = card.querySelector("input")
      if (toggle) toggle.checked = allFlipped
    })
    btnFlipAll.textContent = allFlipped ? "Tout remettre côté question" : "Tout retourner"
  })
  }
  start()
  document.addEventListener("render", start)
  document.addEventListener("DOMContentLoaded", start)
})()
