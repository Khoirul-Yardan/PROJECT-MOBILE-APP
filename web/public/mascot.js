// Gambar dasar sama untuk tiap lapisan. Pangkal sayap dan leher berada
// pada koordinat ilustrasi asli 384 × 384, terlepas dari lebar tampilan.
export function mascot() {
  return `<svg class="nw-bird" viewBox="0 0 384 384" aria-hidden="true" focusable="false">
    <image class="nw-body" href="assets/perawat.webp" width="384" height="384"/>
    <g class="nw-head">
      <image class="nw-face" href="assets/perawat.webp" width="384" height="384"/>
      <g class="nw-lids">
        <path fill="#fff" d="M152 54q27-25 41 5v15l-30 1zm59-9q9-9 16 5l2 15-17-2z"/>
        <path d="M161 59q14 13 28 0m24-4q6 9 12 0" fill="none" stroke="#092553" stroke-width="3.4" stroke-linecap="round"/>
      </g>
      <path fill="#fff" d="M186 74l39 1-11 21-20-7z"/>
      <g class="nw-jaw">
        <path d="M188 74q22 37 31 1z" fill="#ffc35b" stroke="#482507" stroke-width="2"/>
        <path d="M191 74q19 26 25 1z" fill="#63271e"/>
        <path d="M200 81q7-2 12 4-4 5-12-4" fill="#f78364"/>
      </g>
      <path d="M188 74c13 1 13-13 25-11q8 1 10 13c-13-2-17 6-35-2z" fill="#ffbd4e" stroke="#482507" stroke-width="2"/>
      <path d="M206 70q2-4 5 0" fill="#a35e22"/>
    </g>
    <g class="nw-wing">
      <image class="nw-feathers" href="assets/perawat.webp" width="384" height="384"/>
      <g class="nw-tools" stroke="#0a3158" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" fill="white">
        <g class="nw-board">
          <rect x="277" y="44" width="94" height="81" rx="14"/>
          <path fill="#66dbce" d="M287 58h31l-5 44h-20Z"/>
          <path fill="#ffbc55" d="M327 94q5-4 5-17a13 13 0 1 1 26 0q0 13 5 17ZM342 103h6"/>
        </g>
        <g class="nw-record">
          <rect x="273" y="20" width="88" height="108" rx="11" fill="#ffbe55"/>
          <rect x="281" y="29" width="72" height="90" rx="5"/>
          <rect x="297" y="13" width="40" height="20" rx="6" fill="#84e4cf"/>
          <path d="M295 55h42m-42 16h30" stroke="#7394ac"/>
          <path class="nw-tick" d="M302 92l10 10 21-22" pathLength="1" fill="none" stroke="#00796e" stroke-width="8"/>
        </g>
        <g class="nw-speech">
          <path d="M284 39h68q21 0 21 22v23q0 21-21 21h-42l-21 17v-17q-24 0-24-21V61q0-22 19-22Z" fill="#cff4eb"/>
          <g fill="#064d67" stroke="none"><circle cx="293" cy="72" r="7"/><circle cx="319" cy="72" r="7"/><circle cx="345" cy="72" r="7"/></g>
        </g>
        <g class="nw-settings">
          <rect x="275" y="36" width="96" height="87" rx="16"/>
          <path d="M292 65h61m-61 29h61"/>
          <circle class="nw-slider" cx="302" cy="65" r="10" fill="#73dfce"/>
          <circle cx="340" cy="94" r="10" fill="#ffc85c"/>
        </g>
        <g class="nw-shield">
          <path d="M321 22l47 18v24q0 43-47 64-46-21-46-64V40z" fill="#007d73"/>
          <path class="nw-tick" d="M300 69l14 15 27-31" stroke="#fff" stroke-width="10" pathLength="1" fill="none"/>
        </g>
        <g class="nw-done">
          <circle cx="321" cy="74" r="51" fill="#007d73"/>
          <path class="nw-tick" d="M296 74l18 17 32-36" stroke="#fff" stroke-width="11" pathLength="1" fill="none"/>
        </g>
        <path class="nw-grip" d="M292 121q7-17 33-12 8 4 1 11 10 5 0 13-13 7-29 3" />
      </g>
    </g>
  </svg>`;
}
