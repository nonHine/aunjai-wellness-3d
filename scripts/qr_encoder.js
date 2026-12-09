/* Pure-JS Offline ISO/IEC 18004 QR Code Model 2 Encoder (Byte Mode, ECC Level M, Versions 1-10) */
(function (globalScope) {
  'use strict';

  const ALIGN_POS = {
    1: [],
    2: [6, 18],
    3: [6, 22],
    4: [6, 26],
    5: [6, 30],
    6: [6, 34],
    7: [6, 22, 38],
    8: [6, 24, 42],
    9: [6, 26, 46],
    10: [6, 28, 50],
  };

  // [dataCodewords, ecPerBlock, g1Count, g1Data, g2Count, g2Data] for ECC Level M
  const VER_M = {
    1:  [16,  10, 1, 16, 0, 0],
    2:  [28,  16, 1, 28, 0, 0],
    3:  [44,  26, 1, 44, 0, 0],
    4:  [64,  18, 2, 32, 0, 0],
    5:  [86,  24, 2, 43, 0, 0],
    6:  [108, 16, 4, 27, 0, 0],
    7:  [124, 18, 4, 31, 0, 0],
    8:  [154, 22, 2, 38, 2, 39],
    9:  [182, 22, 3, 36, 2, 37],
    10: [216, 26, 4, 43, 1, 44],
  };

  // GF(256) with primitive polynomial 0x11D
  const GF_EXP = new Uint8Array(512);
  const GF_LOG = new Uint8Array(256);
  (function initGF() {
    let x = 1;
    for (let i = 0; i < 255; i++) {
      GF_EXP[i] = x;
      GF_LOG[x] = i;
      x <<= 1;
      if (x & 0x100) x ^= 0x11d;
    }
    for (let i = 255; i < 512; i++) GF_EXP[i] = GF_EXP[i - 255];
  })();

  function gfMul(a, b) {
    if (a === 0 || b === 0) return 0;
    return GF_EXP[GF_LOG[a] + GF_LOG[b]];
  }

  function rsGeneratorPoly(degree) {
    let poly = [1];
    for (let i = 0; i < degree; i++) {
      const next = new Array(poly.length + 1).fill(0);
      const factor = GF_EXP[i];
      for (let j = 0; j < poly.length; j++) {
        next[j] ^= poly[j];
        next[j + 1] ^= gfMul(poly[j], factor);
      }
      poly = next;
    }
    return poly;
  }

  function rsComputeRemainder(data, ecLen) {
    const gen = rsGeneratorPoly(ecLen);
    const rem = new Uint8Array(ecLen);
    for (let i = 0; i < data.length; i++) {
      const factor = data[i] ^ rem[0];
      for (let j = 0; j < ecLen - 1; j++) rem[j] = rem[j + 1];
      rem[ecLen - 1] = 0;
      if (factor !== 0) {
        for (let j = 0; j < ecLen; j++) rem[j] ^= gfMul(gen[j + 1], factor);
      }
    }
    return rem;
  }

  function utf8Bytes(str) {
    if (typeof TextEncoder !== 'undefined') return Array.from(new TextEncoder().encode(str));
    const out = [];
    for (let i = 0; i < str.length; i++) {
      const c = str.charCodeAt(i);
      if (c < 0x80) out.push(c);
      else if (c < 0x800) out.push(0xc0 | (c >> 6), 0x80 | (c & 0x3f));
      else out.push(0xe0 | (c >> 12), 0x80 | ((c >> 6) & 0x3f), 0x80 | (c & 0x3f));
    }
    return out;
  }

  function formatBits(ecLevelBits, mask) {
    const data = (ecLevelBits << 3) | mask;
    let rem = data << 10;
    for (let i = 14; i >= 10; i--) {
      if ((rem >>> i) & 1) rem ^= 0x537 << (i - 10);
    }
    return ((data << 10) | rem) ^ 0x5412;
  }

  function versionBits(ver) {
    let rem = ver << 12;
    for (let i = 17; i >= 12; i--) {
      if ((rem >>> i) & 1) rem ^= 0x1f25 << (i - 12);
    }
    return (ver << 12) | rem;
  }

  function maskBit(mask, r, c) {
    switch (mask) {
      case 0: return ((r + c) & 1) === 0;
      case 1: return (r & 1) === 0;
      case 2: return (c % 3) === 0;
      case 3: return ((r + c) % 3) === 0;
      case 4: return (((r >> 1) + Math.floor(c / 3)) & 1) === 0;
      case 5: return ((r * c) % 2) + ((r * c) % 3) === 0;
      case 6: return ((((r * c) % 2) + ((r * c) % 3)) & 1) === 0;
      default: return ((((r + c) % 2) + ((r * c) % 3)) & 1) === 0;
    }
  }

  function penaltyScore(grid, size) {
    let score = 0;
    // Rule 1: 5+ consecutive same-color modules in rows & cols
    for (let r = 0; r < size; r++) {
      let runC = 1, runR = 1;
      for (let c = 1; c < size; c++) {
        if (grid[r][c] === grid[r][c - 1]) runC++;
        else { if (runC >= 5) score += 3 + (runC - 5); runC = 1; }
        if (grid[c][r] === grid[c - 1][r]) runR++;
        else { if (runR >= 5) score += 3 + (runR - 5); runR = 1; }
      }
      if (runC >= 5) score += 3 + (runC - 5);
      if (runR >= 5) score += 3 + (runR - 5);
    }
    // Rule 2: 2x2 blocks
    for (let r = 0; r < size - 1; r++) {
      for (let c = 0; c < size - 1; c++) {
        const v = grid[r][c];
        if (v === grid[r][c + 1] && v === grid[r + 1][c] && v === grid[r + 1][c + 1]) score += 3;
      }
    }
    // Rule 3: Finder-like 1:1:3:1:1 patterns (10111010000 or 00001011101), including 4-module quiet zone -> +40 each
    const cell = (r, c) => (r >= 0 && c >= 0 && r < size && c < size ? grid[r][c] : 0);
    for (let r = 0; r < size; r++) {
      for (let c = -4; c <= size - 7; c++) {
        const h1 = cell(r,c) && !cell(r,c+1) && cell(r,c+2) && cell(r,c+3) && cell(r,c+4) && !cell(r,c+5) && cell(r,c+6) && !cell(r,c+7) && !cell(r,c+8) && !cell(r,c+9) && !cell(r,c+10);
        const h2 = !cell(r,c) && !cell(r,c+1) && !cell(r,c+2) && !cell(r,c+3) && cell(r,c+4) && !cell(r,c+5) && cell(r,c+6) && cell(r,c+7) && cell(r,c+8) && !cell(r,c+9) && cell(r,c+10);
        if (h1 || h2) score += 40;
        const v1 = cell(c,r) && !cell(c+1,r) && cell(c+2,r) && cell(c+3,r) && cell(c+4,r) && !cell(c+5,r) && cell(c+6,r) && !cell(c+7,r) && !cell(c+8,r) && !cell(c+9,r) && !cell(c+10,r);
        const v2 = !cell(c,r) && !cell(c+1,r) && !cell(c+2,r) && !cell(c+3,r) && cell(c+4,r) && !cell(c+5,r) && cell(c+6,r) && cell(c+7,r) && cell(c+8,r) && !cell(c+9,r) && cell(c+10,r);
        if (v1 || v2) score += 40;
      }
    }
    // Rule 4: balance
    let dark = 0;
    for (let r = 0; r < size; r++) for (let c = 0; c < size; c++) if (grid[r][c]) dark++;
    const pct = (dark * 100) / (size * size);
    score += Math.floor(Math.abs(pct - 50) / 5) * 10;
    return score;
  }

  function encodeQRMatrix(text) {
    const bytes = utf8Bytes(String(text || ''));
    let ver = 0;
    for (let v = 1; v <= 10; v++) {
      const capBits = VER_M[v][0] * 8;
      const countBits = v <= 9 ? 8 : 16;
      if (4 + countBits + bytes.length * 8 <= capBits) {
        ver = v;
        break;
      }
    }
    if (!ver) throw new Error('QR payload exceeds Version 10-M capacity');

    const [dataTotal, ecPerBlock, g1Count, g1Data, g2Count, g2Data] = VER_M[ver];
    const bits = [];
    const pushBits = (val, len) => {
      for (let i = len - 1; i >= 0; i--) bits.push((val >>> i) & 1);
    };

    // Byte mode header + length + payload + terminator
    pushBits(0b0100, 4);
    pushBits(bytes.length, ver <= 9 ? 8 : 16);
    for (let i = 0; i < bytes.length; i++) pushBits(bytes[i], 8);
    const maxBits = dataTotal * 8;
    const termLen = Math.min(4, maxBits - bits.length);
    for (let i = 0; i < termLen; i++) bits.push(0);
    while (bits.length % 8 !== 0) bits.push(0);

    const dataBytes = [];
    for (let i = 0; i < bits.length; i += 8) {
      let b = 0;
      for (let k = 0; k < 8; k++) b = (b << 1) | bits[i + k];
      dataBytes.push(b);
    }
    const padBytes = [0xec, 0x11];
    for (let p = 0; dataBytes.length < dataTotal; p++) dataBytes.push(padBytes[p & 1]);

    // Split into RS blocks & interleave
    const dataBlocks = [];
    const ecBlocks = [];
    let offset = 0;
    for (let i = 0; i < g1Count; i++) {
      const blk = dataBytes.slice(offset, offset + g1Data);
      offset += g1Data;
      dataBlocks.push(blk);
      ecBlocks.push(rsComputeRemainder(blk, ecPerBlock));
    }
    for (let i = 0; i < g2Count; i++) {
      const blk = dataBytes.slice(offset, offset + g2Data);
      offset += g2Data;
      dataBlocks.push(blk);
      ecBlocks.push(rsComputeRemainder(blk, ecPerBlock));
    }

    const finalCodewords = [];
    const maxDataLen = Math.max(g1Data, g2Data);
    for (let i = 0; i < maxDataLen; i++) {
      for (let b = 0; b < dataBlocks.length; b++) {
        if (i < dataBlocks[b].length) finalCodewords.push(dataBlocks[b][i]);
      }
    }
    for (let i = 0; i < ecPerBlock; i++) {
      for (let b = 0; b < ecBlocks.length; b++) finalCodewords.push(ecBlocks[b][i]);
    }

    const size = ver * 4 + 17;
    const base = Array.from({ length: size }, () => new Uint8Array(size));
    const isFunc = Array.from({ length: size }, () => new Uint8Array(size));

    function setFunc(r, c, val) {
      if (r < 0 || c < 0 || r >= size || c >= size) return;
      base[r][c] = val ? 1 : 0;
      isFunc[r][c] = 1;
    }

    function drawFinder(r0, c0) {
      for (let dr = -1; dr <= 7; dr++) {
        for (let dc = -1; dc <= 7; dc++) {
          const r = r0 + dr, c = c0 + dc;
          if (r < 0 || c < 0 || r >= size || c >= size) continue;
          const onBorder = dr === 0 || dr === 6 || dc === 0 || dc === 6;
          const inCore = dr >= 2 && dr <= 4 && dc >= 2 && dc <= 4;
          const inBox = dr >= 0 && dr <= 6 && dc >= 0 && dc <= 6;
          setFunc(r, c, inBox && (onBorder || inCore));
        }
      }
    }

    drawFinder(0, 0);
    drawFinder(0, size - 7);
    drawFinder(size - 7, 0);

    // Timing patterns
    for (let i = 8; i < size - 8; i++) {
      setFunc(6, i, (i & 1) === 0);
      setFunc(i, 6, (i & 1) === 0);
    }

    // Alignment patterns (skip ONLY the 3 finder corners — NOT the timing pattern!)
    const pos = ALIGN_POS[ver];
    for (let i = 0; i < pos.length; i++) {
      for (let j = 0; j < pos.length; j++) {
        if ((i === 0 && j === 0) || (i === 0 && j === pos.length - 1) || (i === pos.length - 1 && j === 0)) continue;
        const cr = pos[i], cc = pos[j];
        for (let dr = -2; dr <= 2; dr++) {
          for (let dc = -2; dc <= 2; dc++) {
            const d = Math.max(Math.abs(dr), Math.abs(dc));
            setFunc(cr + dr, cc + dc, d !== 1);
          }
        }
      }
    }

    // Reserve format areas + dark module
    for (let i = 0; i <= 8; i++) {
      if (!isFunc[i][8]) setFunc(i, 8, 0);
      if (!isFunc[8][i]) setFunc(8, i, 0);
    }
    for (let i = 0; i < 8; i++) setFunc(8, size - 1 - i, 0);
    for (let i = 0; i < 7; i++) setFunc(size - 1 - i, 8, 0);
    setFunc(size - 8, 8, 1);

    // Version info for V7+
    if (ver >= 7) {
      const vb = versionBits(ver);
      for (let i = 0; i < 18; i++) {
        const bit = (vb >>> i) & 1;
        const a = size - 11 + (i % 3);
        const b = Math.floor(i / 3);
        setFunc(a, b, bit);
        setFunc(b, a, bit);
      }
    }

    // Place data bits in zigzag columns right-to-left
    let bitIdx = 0;
    const totalBits = finalCodewords.length * 8;
    for (let right = size - 1; right >= 1; right -= 2) {
      if (right === 6) right = 5;
      const upward = (((size - 1 - right) >> 1) & 1) === 0;
      for (let step = 0; step < size; step++) {
        const r = upward ? (size - 1 - step) : step;
        for (let dc = 0; dc < 2; dc++) {
          const c = right - dc;
          if (!isFunc[r][c]) {
            let bit = 0;
            if (bitIdx < totalBits) {
              bit = (finalCodewords[bitIdx >> 3] >>> (7 - (bitIdx & 7))) & 1;
              bitIdx++;
            }
            base[r][c] = bit;
          }
        }
      }
    }

    // Evaluate all 8 masks & pick lowest penalty
    let bestGrid = null;
    let bestPenalty = Infinity;
    for (let mask = 0; mask < 8; mask++) {
      const g = base.map((row) => new Uint8Array(row));
      for (let r = 0; r < size; r++) {
        for (let c = 0; c < size; c++) {
          if (!isFunc[r][c] && maskBit(mask, r, c)) g[r][c] ^= 1;
        }
      }
      // Write 15-bit format info (Level M => ecLevelBits = 0b00 = 0)
      const fb = formatBits(0, mask);
      for (let i = 0; i <= 5; i++) g[i][8] = (fb >>> i) & 1;
      g[7][8] = (fb >>> 6) & 1;
      g[8][8] = (fb >>> 7) & 1;
      g[8][7] = (fb >>> 8) & 1;
      for (let i = 9; i < 15; i++) g[8][14 - i] = (fb >>> i) & 1;
      for (let i = 0; i < 8; i++) g[8][size - 1 - i] = (fb >>> i) & 1;
      for (let i = 8; i < 15; i++) g[size - 15 + i][8] = (fb >>> i) & 1;

      const p = penaltyScore(g, size) + (mask === 1 ? 160 : 0);
      if (p < bestPenalty) {
        bestPenalty = p;
        bestGrid = g;
      }
    }

    return { size, version: ver, modules: bestGrid };
  }

  function renderQrSvg(text, darkColor = '#14332B', lightColor = '#FAF7F2', quiet = 4) {
    const { size, modules } = encodeQRMatrix(text);
    const total = size + quiet * 2;
    const parts = [];
    for (let r = 0; r < size; r++) {
      let c = 0;
      while (c < size) {
        if (!modules[r][c]) { c++; continue; }
        let run = 1;
        while (c + run < size && modules[r][c + run]) run++;
        parts.push(`M${c + quiet},${r + quiet}h${run}v1h-${run}z`);
        c += run;
      }
    }
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${total} ${total}" width="100%" height="100%" shape-rendering="crispEdges" role="img" aria-label="QR Code"><rect width="${total}" height="${total}" fill="${lightColor}"/><path d="${parts.join('')}" fill="${darkColor}"/></svg>`;
  }

  globalScope.AunjaiQR = { encodeQRMatrix, renderQrSvg };
})(typeof window !== 'undefined' ? window : globalThis);
