// ============ FILL ROW WITH WORD (AUTO WRITE) ============
function fillRow(rowIndex, word) {
    let letters = word.split("");
    let cells = document.querySelectorAll(`.cell[data-row="${rowIndex}"]`);

    cells.forEach((cell, i) => {
        cell.innerText = letters[i] || "";
    });
}

// ============ CELL CLICK (Grey → Yellow → Green) ============
document.querySelectorAll(".cell").forEach(cell => {
    cell.addEventListener("click", () => {
        if (cell.classList.contains("green")) {
            cell.classList.remove("green");
            cell.classList.remove("yellow");
        } else if (cell.classList.contains("yellow")) {
            cell.classList.remove("yellow");
            cell.classList.add("green");
        } else {
            cell.classList.add("yellow");
        }
    });
});

// Convert board row to G/Y/B pattern
function getPattern(rowIndex) {
    let cells = document.querySelectorAll(`.cell[data-row="${rowIndex}"]`);
    let pattern = "";

    cells.forEach(cell => {
        if (cell.classList.contains("green")) pattern += "G";
        else if (cell.classList.contains("yellow")) pattern += "Y";
        else pattern += "B";
    });

    return pattern;
}

// Current row tracker
window.currentRow = 0;

// ============ FIRST WORD FILL (CRANE) ============
window.onload = () => {
    const firstWord = document.getElementById("guess").innerText.trim();
    fillRow(0, firstWord);
};

// ============ SUBMIT FEEDBACK ============
document.getElementById("submit").onclick = async () => {
    let row = window.currentRow;
    let pattern = getPattern(row);

    if (!pattern || pattern.length !== 5) {
        alert("Isi warna dulu dengan klik kotak!");
        return;
    }

    const res = await fetch("/guess", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({pattern})
    });

    const data = await res.json();
    if (data.error) return alert(data.error);

    // Update UI text
    document.getElementById("guess").innerText = data.next_guess;
    document.getElementById("candidates").innerText = data.candidates;
    document.getElementById("step").innerText = data.step;

    // Move to next row
    window.currentRow++;

    // ✔ FILL NEXT ROW AUTO!
    fillRow(window.currentRow, data.next_guess);
};

// ============ NOT FOUND ============
document.getElementById("notfound").onclick = async () => {
    const res = await fetch("/notfound", {method: "POST"});
    const data = await res.json();

    if (data.error) return alert(data.error);

    document.getElementById("guess").innerText = data.next_guess;
    document.getElementById("candidates").innerText = data.candidates;

    // ✔ FILL NEXT ROW AUTO (tanpa naik step)
    fillRow(window.currentRow, data.next_guess);
};

// ============ RESET ============
document.getElementById("reset").onclick = async () => {
    const res = await fetch("/reset", {method: "POST"});
    const data = await res.json();

    document.getElementById("guess").innerText = data.next_guess;
    document.getElementById("candidates").innerText = data.candidates;
    document.getElementById("step").innerText = data.step;

    // Clear grid colors + text
    document.querySelectorAll(".cell").forEach(cell => {
        cell.classList.remove("green");
        cell.classList.remove("yellow");
        cell.innerText = "";
    });

    // Reset state
    window.currentRow = 0;

    // ✔ Fill first row again with CRANE
    fillRow(0, data.next_guess);
};
