/* ============================================================================
   AUNJAI WELLNESS KHON KAEN — LIVING 3D ECOSYSTEM MODULE
   (34 Working NPCs + Physical Interactions + Real Pull-In/Reverse-Out Parking
    + Animated Barrier Gate + North G7 Delivery Truck + 6 Sculpted Fauna Groups)
   Shared 1:1 between aunjai_presentation.html & aunjai_mobile_3d.html
============================================================================= */
function createAunjaiLivingWorld(ctx) {
  const { THREE, scene, glowTex, dummy, carHeadMat, carTailMat, carHeadHalos, carHeadHaloSprites } = ctx;

  // ---------------- WAYPOINT ENGINE (FORWARD + TRUE REVERSE MANEUVER SUPPORT) ----------------
  function buildWaypointLoop(nodes, defaultSpeed) {
    const segs = [];
    let totalT = 0;
    for (let i = 0; i < nodes.length; i++) {
      const a = nodes[i];
      const b = nodes[(i + 1) % nodes.length];
      const dwell = a[3] || 0;
      const rev = !!a[4];
      const spd = a[5] || defaultSpeed;
      const forcedYaw = a[6]; // optional explicit yaw during dwell
      if (dwell > 0) {
        const dyaw = (typeof forcedYaw === 'number')
          ? forcedYaw
          : Math.atan2(b[0] - a[0], b[2] - a[2]) + (rev ? Math.PI : 0);
        segs.push({ kind: 'dwell', t0: totalT, t1: totalT + dwell, p: a, yaw: dyaw, rev, idx: i });
        totalT += dwell;
      }
      const dist = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
      const moveT = Math.max(dist / spd, 0.06);
      const myaw = Math.atan2(b[0] - a[0], b[2] - a[2]) + (rev ? Math.PI : 0);
      segs.push({ kind: 'move', t0: totalT, t1: totalT + moveT, a, b, yaw: myaw, rev, idx: i });
      totalT += moveT;
    }
    return { segs, totalT };
  }

  function lerpAngle(a, b, t) {
    let diff = ((b - a + Math.PI) % (Math.PI * 2)) - Math.PI;
    if (diff < -Math.PI) diff += Math.PI * 2;
    return a + diff * t;
  }

  function sampleWaypointLoop(loop, tSec) {
    let tm = tSec % loop.totalT;
    if (tm < 0) tm += loop.totalT;
    for (let sIdx = 0; sIdx < loop.segs.length; sIdx++) {
      const s = loop.segs[sIdx];
      if (tm >= s.t0 && tm <= s.t1) {
        if (s.kind === 'dwell') {
          return { x: s.p[0], y: s.p[1], z: s.p[2], yaw: s.yaw, moving: false, rev: s.rev, segIdx: s.idx, phase: (tm - s.t0) / Math.max(s.t1 - s.t0, 0.01) };
        }
        const alpha = (tm - s.t0) / Math.max(s.t1 - s.t0, 0.01);
        const prevS = loop.segs[(sIdx - 1 + loop.segs.length) % loop.segs.length];
        const yaw = alpha < 0.22 ? lerpAngle(prevS.yaw, s.yaw, alpha / 0.22) : s.yaw;
        return {
          x: s.a[0] + (s.b[0] - s.a[0]) * alpha,
          y: s.a[1] + (s.b[1] - s.a[1]) * alpha,
          z: s.a[2] + (s.b[2] - s.a[2]) * alpha,
          yaw,
          moving: true,
          rev: s.rev,
          segIdx: s.idx,
          phase: alpha
        };
      }
    }
    return { x: 0, y: 0, z: 0, yaw: 0, moving: false, rev: false, segIdx: 0, phase: 0 };
  }

  // ---------------- SHARED MATERIALS & GEOMETRIES ----------------
  const matCache = new Map();
  function getMat(hex, rough = 0.78, metal = 0.0, emitHex = 0x000000, emitInt = 0.0) {
    const k = `${hex}_${rough}_${metal}_${emitHex}_${emitInt}`;
    if (!matCache.has(k)) {
      const opts = { color: hex, roughness: rough, metalness: metal };
      if (emitInt > 0) { opts.emissive = emitHex; opts.emissiveIntensity = emitInt; }
      matCache.set(k, new THREE.MeshStandardMaterial(opts));
    }
    return matCache.get(k);
  }

  // ---------------- 1. AUTOMATIC BARRIER GATE ARM BESIDE GUARD HOUSE ----------------
  // Pedestal top in Blender (-25.70, -4.45, 0.96) -> Three.js (-25.70, 0.96, +4.45)
  const barrierPivot = new THREE.Group();
  barrierPivot.position.set(-25.70, 0.96, 4.45);
  const armRedMat = getMat(0xc83228, 0.40, 0.15);
  const armWhiteMat = getMat(0xfaf7f2, 0.38, 0.10);
  const armSegGeo = new THREE.BoxGeometry(0.08, 0.10, 0.50);
  for (let i = 0; i < 8; i++) {
    const seg = new THREE.Mesh(armSegGeo, (i % 2 === 0) ? armRedMat : armWhiteMat);
    seg.position.set(0, 0, -0.30 - i * 0.50);
    seg.castShadow = true;
    barrierPivot.add(seg);
  }
  scene.add(barrierPivot);

  const barrierBeaconMat = new THREE.MeshStandardMaterial({
    color: 0xff5242, emissive: 0xff3b2f, emissiveIntensity: 1.4, roughness: 0.25
  });
  const barrierBeacon = new THREE.Mesh(new THREE.SphereGeometry(0.10, 8, 6), barrierBeaconMat);
  barrierBeacon.position.set(-25.70, 1.34, 4.45);
  scene.add(barrierBeacon);
  let barrierOpenAmt = 0.0;

  // ---------------- 2. UPGRADED VEHICLES (REAL PULL-IN/REVERSE-OUT PARKING + G7 DELIVERY TRUCK) ----------------
  const wheelGeo = new THREE.CylinderGeometry(0.34, 0.34, 0.22, 10);
  const hubGeo = new THREE.CylinderGeometry(0.18, 0.18, 0.24, 8);
  const wheelMat = getMat(0x1b1d1e, 0.90);
  const alloyMat = getMat(0xd4d8dc, 0.22, 0.85);
  const glassCabMat = getMat(0xc4dce3, 0.14, 0.22);
  const revLightMat = new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xfff4d6, emissiveIntensity: 0.0 });
  const hazardMat = new THREE.MeshStandardMaterial({ color: 0xffa822, emissive: 0xff9800, emissiveIntensity: 0.2 });

  function createDetailedVehicle({ bodyColor, kind = 'sedan' }) {
    const cg = new THREE.Group();
    const isVan = kind === 'van';
    const isTruck = kind === 'truck';
    const len = isTruck ? 4.85 : (isVan ? 4.45 : 3.85);
    const wid = isTruck ? 1.88 : (isVan ? 1.80 : 1.72);
    const bodyMat = getMat(bodyColor, 0.32, 0.30);

    if (isTruck) {
      // Dedicated G7 Supply Delivery Box Truck (Front cab + white insulated cargo box + stripe)
      const chassis = new THREE.Mesh(new THREE.BoxGeometry(wid, 0.38, len), getMat(0x2c3234, 0.78));
      chassis.position.set(0, 0.50, 0); cg.add(chassis);
      const cab = new THREE.Mesh(new THREE.BoxGeometry(wid - 0.08, 1.35, 1.45), bodyMat);
      cab.position.set(0, 1.18, len * 0.5 - 0.78); cab.castShadow = true; cg.add(cab);
      const wind = new THREE.Mesh(new THREE.BoxGeometry(wid - 0.16, 0.62, 0.12), glassCabMat);
      wind.position.set(0, 1.42, len * 0.5 - 0.06); cg.add(wind);
      const cargo = new THREE.Mesh(new THREE.BoxGeometry(wid + 0.04, 1.82, 3.10), getMat(0xf5f2eb, 0.45));
      cargo.position.set(0, 1.56, -0.78); cargo.castShadow = true; cg.add(cargo);
      const cStripe = new THREE.Mesh(new THREE.BoxGeometry(wid + 0.07, 0.24, 3.12), getMat(0x14332b, 0.55));
      cStripe.position.set(0, 1.35, -0.78); cg.add(cStripe);
      const cGold = new THREE.Mesh(new THREE.BoxGeometry(wid + 0.07, 0.09, 3.12), getMat(0xd9a76a, 0.42, 0.35));
      cGold.position.set(0, 1.52, -0.78); cg.add(cGold);
    } else {
      const bh = isVan ? 1.18 : 0.68;
      const body = new THREE.Mesh(new THREE.BoxGeometry(wid, bh, len), bodyMat);
      body.position.y = 0.34 + bh * 0.5; body.castShadow = true; cg.add(body);
      const bumpF = new THREE.Mesh(new THREE.BoxGeometry(wid * 0.94, 0.22, 0.12), getMat(0x282b2d, 0.55, 0.3));
      bumpF.position.set(0, 0.42, len * 0.5 + 0.03); cg.add(bumpF);
      const bumpR = bumpF.clone(); bumpR.position.z = -len * 0.5 - 0.03; cg.add(bumpR);
      if (isVan) {
        const winBand = new THREE.Mesh(new THREE.BoxGeometry(wid - 0.08, 0.56, len - 0.48), glassCabMat);
        winBand.position.set(0, 1.46, 0.04); cg.add(winBand);
        const roofCap = new THREE.Mesh(new THREE.BoxGeometry(wid - 0.12, 0.12, len - 0.65), bodyMat);
        roofCap.position.set(0, 1.80, 0.02); cg.add(roofCap);
        const stripe = new THREE.Mesh(new THREE.BoxGeometry(wid + 0.03, 0.20, len - 0.04), getMat(0xc2593a, 0.48));
        stripe.position.y = 0.88; cg.add(stripe);
      } else {
        const cabin = new THREE.Mesh(new THREE.BoxGeometry(wid - 0.20, 0.56, 1.94), glassCabMat);
        cabin.position.set(0, 1.24, -0.14); cabin.castShadow = true; cg.add(cabin);
        const roofCap = new THREE.Mesh(new THREE.BoxGeometry(wid - 0.26, 0.08, 1.56), bodyMat);
        roofCap.position.set(0, 1.53, -0.16); cg.add(roofCap);
      }
    }

    const wheelMeshes = [];
    const wxOff = wid * 0.49;
    const wzOff = len * 0.30;
    [[-wxOff, -wzOff], [wxOff, -wzOff], [-wxOff, wzOff], [wxOff, wzOff]].forEach(([wx, wz]) => {
      const wg = new THREE.Group();
      wg.position.set(wx, 0.34, wz);
      const wh = new THREE.Mesh(wheelGeo, wheelMat); wh.rotation.z = Math.PI / 2; wg.add(wh);
      const hb = new THREE.Mesh(hubGeo, alloyMat); hb.rotation.z = Math.PI / 2; wg.add(hb);
      cg.add(wg);
      wheelMeshes.push(wg);
    });

    const revMeshes = [];
    const hazMeshes = [];
    [-wid * 0.32, wid * 0.32].forEach(hx => {
      const hl = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.16, 0.08), carHeadMat);
      hl.position.set(hx, 0.68, len * 0.5 + 0.03); cg.add(hl);
      const tl = new THREE.Mesh(new THREE.BoxGeometry(0.30, 0.15, 0.08), carTailMat);
      tl.position.set(hx, 0.68, -len * 0.5 - 0.03); cg.add(tl);
      if (kind === 'sedan') {
        const rl = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.12, 0.09), revLightMat.clone());
        rl.position.set(hx * 0.65, 0.68, -len * 0.5 - 0.035); cg.add(rl);
        revMeshes.push(rl);
      }
      if (isTruck) {
        const hz = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.14, 0.10), hazardMat.clone());
        hz.position.set(hx * 1.15, 0.72, -len * 0.5 - 0.04); cg.add(hz);
        hazMeshes.push(hz);
      }
    });

    const hHaloMat = new THREE.SpriteMaterial({
      map: glowTex, color: 0xffe49e, transparent: true, opacity: 0.0,
      blending: THREE.AdditiveBlending, depthWrite: false
    });
    const hHalo = new THREE.Sprite(hHaloMat);
    hHalo.position.set(0, 0.68, len * 0.5 + 0.35);
    hHalo.scale.set(3.2, 1.8, 1);
    hHalo.visible = false;
    cg.add(hHalo);
    carHeadHalos.push(hHaloMat);
    carHeadHaloSprites.push(hHalo);

    cg.userData = { wheelMeshes, revMeshes, hazMeshes, isTruck };
    scene.add(cg);
    return cg;
  }

  // Vehicle 1: Emerald Family Sedan -> Enters South Entry Lane (Barrier Lifts!) -> PULLS NOSE-IN INTO BAY S2 (-20.55, +13.05) -> PARKS 13s -> REVERSES OUT -> EXITS NORTH LANE!
  const visitorParkLoop = buildWaypointLoop([
    [-34.3, 0.0,  24.5, 0.0, false, 6.2],
    [-34.3, 0.0,   2.2, 0.0, false, 5.2],
    [-29.2, 0.02,  2.2, 0.9, false, 3.6, Math.PI / 2],    // Brief slow-down at Guard & Barrier Gate!
    [-22.2, 0.08,  2.2, 0.0, false, 4.0],
    [-20.55,0.08,  6.8, 0.0, false, 3.2],
    [-20.55,0.08, 12.90, 13.0, false, 2.2, 0.0],          // PARKED cleanly inside Bay S2 facing South Fence (wheel stop @ +15.32)!
    [-20.55,0.08, 12.90, 0.4, true,  2.0, 0.0],           // Reverse gear engaged!
    [-20.55,0.08,  7.6,  0.0, true,  2.2],                // Reversing straight out of Bay S2 (nose stays South!)
    [-23.2, 0.08,  5.6,  0.4, true,  2.2],                // Swing tail out into courtyard aisle
    [-23.2, 0.08, -2.2,  0.0, false, 3.8],                // Forward toward North Exit Lane
    [-29.2, 0.02, -2.2,  0.0, false, 4.5],
    [-38.7, 0.0,  -2.2,  0.0, false, 6.0],
    [-38.7, 0.0, -25.0,  0.0, false, 6.8],
    [ 36.0, 0.0, -25.0,  0.0, false, 6.8],
    [ 36.0, 0.0,  24.5,  0.0, false, 6.8]
  ], 5.6);

  // Vehicle 2: AunJai Family Drop-Off Van -> Enters South Entry Lane (Barrier Lifts!) -> Pauses at Front Portico Drop-off -> Exits North Lane!
  const familyVanLoop = buildWaypointLoop([
    [-34.3, 0.0, -25.0, 0.0, false, 6.5],
    [-34.3, 0.0,   2.2, 0.0, false, 4.8],
    [-29.2, 0.02,  2.2, 0.8, false, 3.6, Math.PI / 2],    // Slow for Barrier Gate + Guard salute
    [-20.2, 0.08,  2.2, 0.0, false, 3.6],
    [-20.2, 0.08, -0.8, 6.5, false, 3.0, Math.PI],        // Drop-off pause directly beside Front UD Portico!
    [-22.6, 0.08, -2.2, 0.0, false, 3.8],
    [-29.2, 0.02, -2.2, 0.0, false, 4.8],
    [-34.3, 0.0,  -2.2, 0.0, false, 5.8],
    [-34.3, 0.0,  23.7, 0.0, false, 6.5],
    [ 33.0, 0.0,  23.7, 0.0, false, 6.5],
    [ 33.0, 0.0, -25.0, 0.0, false, 6.5]
  ], 5.8);

  // Vehicle 3: Dedicated North G7 Supply Delivery Box Truck -> Pulls up outside North Service Gate (-0.3, -21.0), hazards blink for 12s!
  const deliveryTruckLoop = buildWaypointLoop([
    [-38.7, 0.0, -23.5, 0.0, false, 5.8],
    [ -5.5, 0.0, -23.5, 0.0, false, 4.6],
    [ -0.3, 0.0, -21.2, 12.5, false, 3.0, Math.PI / 2],   // Parked cleanly at G7 North Service Bay!
    [  5.2, 0.0, -23.5, 0.0, false, 4.6],
    [ 33.0, 0.0, -23.5, 0.0, false, 6.0],
    [ 33.0, 0.0,  26.5, 0.0, false, 6.2],
    [-38.7, 0.0,  26.5, 0.0, false, 6.2]
  ], 5.5);

  // Vehicles 4 & 5: Khon Kaen Street Background Traffic
  const cityLoop1 = buildWaypointLoop([
    [-38.7, 0.0, -27.5, 0], [-38.7, 0.0, 27.5, 0], [36.0, 0.0, 27.5, 0], [36.0, 0.0, -27.5, 0]
  ], 6.8);
  const cityLoop2 = buildWaypointLoop([
    [ 33.0, 0.0,  23.7, 0], [-34.3, 0.0, 23.7, 0], [-34.3, 0.0, -23.7, 0], [33.0, 0.0, -23.7, 0]
  ], 6.4);

  const visitorCarMesh = createDetailedVehicle({ bodyColor: 0x26594c, kind: 'sedan' });
  const familyVanMesh  = createDetailedVehicle({ bodyColor: 0xfaf7f2, kind: 'van' });
  const deliveryTruckMesh = createDetailedVehicle({ bodyColor: 0xeae5db, kind: 'truck' });
  const wpVehicles = [
    { mesh: visitorCarMesh,    loop: visitorParkLoop,   offset: 2.0,  usesGate: true },
    { mesh: familyVanMesh,     loop: familyVanLoop,     offset: 22.0, usesGate: true },
    { mesh: deliveryTruckMesh, loop: deliveryTruckLoop, offset: 4.0,  usesGate: false },
    { mesh: createDetailedVehicle({ bodyColor: 0xc2593a, kind: 'sedan' }), loop: cityLoop1, offset: 3.5, usesGate: false },
    { mesh: createDetailedVehicle({ bodyColor: 0xd9a76a, kind: 'sedan' }), loop: cityLoop2, offset: 11.0, usesGate: false },
  ];

  // ---------------- 3. 34 ARTICULATED WORKING NPCS + REAL PROPS + LAYER-AWARE CULLING ----------------
  const npcExtGrp      = new THREE.Group(); scene.add(npcExtGrp);
  const npcF1CommonGrp = new THREE.Group(); scene.add(npcF1CommonGrp);
  const npcF1BedGrp    = new THREE.Group(); scene.add(npcF1BedGrp);
  const npcF2Grp       = new THREE.Group(); scene.add(npcF2Grp);

  const skinMat       = getMat(0xf0c9a8, 0.70);
  const collarMat     = getMat(0xfaf7f2, 0.65);
  const hairSilverMat = getMat(0xd6d4cf, 0.85);
  const hairWhiteMat  = getMat(0xf0eee9, 0.85);
  const hairDarkMat   = getMat(0x28231f, 0.82);
  const chromeNpcMat  = getMat(0xd4d8dc, 0.22, 0.88);
  const wcDarkMat     = getMat(0x222928, 0.78, 0.15);
  const tabletBodyMat = getMat(0x162420, 0.35, 0.45);
  const tabletGlowMat = getMat(0x52e5c8, 0.18, 0.0, 0x3ad6b8, 1.45);
  const woodPropMat   = getMat(0x7c4e29, 0.52);
  const ceramicPropMat= getMat(0xfaf7f2, 0.22);
  const waterCanMat   = getMat(0x2b7a5e, 0.42, 0.20);
  const bookCoverMat  = getMat(0xa8472a, 0.65);

  const headGeo     = new THREE.SphereGeometry(0.19, 10, 8);
  const hairCapGeo  = new THREE.SphereGeometry(0.20, 10, 6, 0, Math.PI * 2, 0, Math.PI * 0.62);
  const bunGeo      = new THREE.SphereGeometry(0.085, 8, 6);
  const torsoGeo    = new THREE.CylinderGeometry(0.18, 0.22, 0.58, 10);
  const collarGeo   = new THREE.CylinderGeometry(0.195, 0.19, 0.11, 10);
  const armGeo      = new THREE.CylinderGeometry(0.052, 0.048, 0.50, 7);
  const legGeo      = new THREE.CylinderGeometry(0.068, 0.062, 0.66, 7);
  const thighGeo    = new THREE.CylinderGeometry(0.072, 0.066, 0.42, 7);
  const shinGeo     = new THREE.CylinderGeometry(0.062, 0.056, 0.44, 7);
  const wcWheelGeo  = new THREE.TorusGeometry(0.27, 0.032, 6, 14);
  const wcCasterGeo = new THREE.CylinderGeometry(0.08, 0.08, 0.04, 8);
  const wcSeatGeo   = new THREE.BoxGeometry(0.56, 0.07, 0.50);
  const wcBackGeo   = new THREE.BoxGeometry(0.54, 0.48, 0.06);
  const wcArmGeo    = new THREE.BoxGeometry(0.05, 0.05, 0.44);
  const wcHandleGeo = new THREE.CylinderGeometry(0.02, 0.02, 0.30, 6);
  const wkLegGeo    = new THREE.CylinderGeometry(0.018, 0.018, 0.82, 6);
  const wkBarGeo    = new THREE.CylinderGeometry(0.020, 0.020, 0.54, 6);
  const wkSideGeo   = new THREE.CylinderGeometry(0.018, 0.018, 0.34, 6);

  function createPerson({
    shirt, pants, hair = 'silver', bun = false, isStaff = false,
    pose = 'stand', prop = 'none', castSh = false, parent = npcExtGrp
  }) {
    const pg = new THREE.Group();
    const shirtMat = getMat(shirt, 0.78);
    const pantsMat = getMat(pants, 0.85);
    const hairMat = hair === 'white' ? hairWhiteMat : (hair === 'dark' ? hairDarkMat : hairSilverMat);
    const seated = (pose === 'seat');
    const yOff = seated ? -0.26 : 0.0;

    // Head + Hair + Optional Senior Bun / Chef Hat
    const headGrp = new THREE.Group();
    headGrp.position.set(0, 1.50 + yOff, 0);
    headGrp.add(new THREE.Mesh(headGeo, skinMat));
    const hCap = new THREE.Mesh(hairCapGeo, hairMat);
    hCap.position.set(0, 0.02, -0.02); hCap.rotation.x = -0.22;
    headGrp.add(hCap);
    if (bun) {
      const hBun = new THREE.Mesh(bunGeo, hairMat);
      hBun.position.set(0, 0.07, -0.20); headGrp.add(hBun);
    }
    if (prop === 'chef') {
      const toqueBase = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.14, 10), collarMat);
      toqueBase.position.set(0, 0.20, 0); headGrp.add(toqueBase);
      const toquePuff = new THREE.Mesh(new THREE.SphereGeometry(0.21, 10, 8), collarMat);
      toquePuff.position.set(0, 0.33, 0); toquePuff.scale.set(1.0, 0.78, 1.0); headGrp.add(toquePuff);
    }
    pg.add(headGrp);

    // Torso + Optional Staff Collar / Chef Apron
    const torso = new THREE.Mesh(torsoGeo, shirtMat);
    torso.position.set(0, 1.04 + yOff, 0);
    if (castSh) torso.castShadow = true;
    pg.add(torso);
    if (isStaff) {
      const collar = new THREE.Mesh(collarGeo, collarMat);
      collar.position.set(0, 1.28 + yOff, 0); pg.add(collar);
    }
    if (prop === 'chef') {
      const apron = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.56, 0.04), collarMat);
      apron.position.set(0, 0.88, 0.21); pg.add(apron);
    }

    // Articulated Shoulder-Pivoted Left & Right Arms
    const armL = new THREE.Group(); armL.position.set(-0.24, 1.27 + yOff, 0);
    const armLMesh = new THREE.Mesh(armGeo, shirtMat); armLMesh.position.y = -0.22; armL.add(armLMesh);
    pg.add(armL);

    const armR = new THREE.Group(); armR.position.set(0.24, 1.27 + yOff, 0);
    const armRMesh = new THREE.Mesh(armGeo, shirtMat); armRMesh.position.y = -0.22; armR.add(armRMesh);
    pg.add(armR);

    let legL = null, legR = null, seatLegL = null, seatLegR = null;
    if (seated) {
      armL.rotation.x = -0.58; armR.rotation.x = -0.58;
      [-0.10, 0.10].forEach((lx, li) => {
        const lg = new THREE.Group();
        lg.position.set(lx, 0.48, 0.02);
        const th = new THREE.Mesh(thighGeo, pantsMat);
        th.rotation.x = Math.PI / 2; th.position.set(0, 0, 0.16); lg.add(th);
        const sh = new THREE.Mesh(shinGeo, pantsMat);
        sh.position.set(0, -0.22, 0.34); lg.add(sh);
        pg.add(lg);
        if (li === 0) seatLegL = lg; else seatLegR = lg;
      });
    } else {
      legL = new THREE.Group(); legL.position.set(-0.10, 0.70, 0);
      const legLMesh = new THREE.Mesh(legGeo, pantsMat); legLMesh.position.y = -0.33; legL.add(legLMesh);
      pg.add(legL);
      legR = new THREE.Group(); legR.position.set(0.10, 0.70, 0);
      const legRMesh = new THREE.Mesh(legGeo, pantsMat); legRMesh.position.y = -0.33; legR.add(legRMesh);
      pg.add(legR);
    }

    // Working Props & Mobility Aids
    if (prop === 'wheelchair') {
      const wc = new THREE.Group();
      const seat = new THREE.Mesh(wcSeatGeo, wcDarkMat); seat.position.set(0, 0.44, 0.04); wc.add(seat);
      const back = new THREE.Mesh(wcBackGeo, wcDarkMat); back.position.set(0, 0.72, -0.22); wc.add(back);
      [-0.31, 0.31].forEach(wx => {
        const bw = new THREE.Mesh(wcWheelGeo, chromeNpcMat); bw.rotation.y = Math.PI / 2; bw.position.set(wx, 0.28, -0.06); wc.add(bw);
        const fw = new THREE.Mesh(wcCasterGeo, wcDarkMat); fw.rotation.z = Math.PI / 2; fw.position.set(wx * 0.85, 0.08, 0.32); wc.add(fw);
        const ar = new THREE.Mesh(wcArmGeo, chromeNpcMat); ar.position.set(wx * 0.92, 0.64, 0.04); wc.add(ar);
        const hd = new THREE.Mesh(wcHandleGeo, chromeNpcMat); hd.rotation.x = Math.PI / 2; hd.position.set(wx * 0.74, 0.96, -0.34); wc.add(hd);
      });
      pg.add(wc);
    } else if (prop === 'walker') {
      armL.rotation.x = -0.68; armR.rotation.x = -0.68;
      const wk = new THREE.Group();
      [[-0.26, 0.26], [0.26, 0.26], [-0.26, 0.56], [0.26, 0.56]].forEach(([wx, wz]) => {
        const wl = new THREE.Mesh(wkLegGeo, chromeNpcMat); wl.position.set(wx, 0.41, wz); wk.add(wl);
      });
      const fBar = new THREE.Mesh(wkBarGeo, chromeNpcMat); fBar.rotation.z = Math.PI / 2; fBar.position.set(0, 0.80, 0.56); wk.add(fBar);
      [-0.26, 0.26].forEach(wx => {
        const sBar = new THREE.Mesh(wkSideGeo, chromeNpcMat); sBar.rotation.x = Math.PI / 2; sBar.position.set(wx, 0.81, 0.41); wk.add(sBar);
      });
      pg.add(wk);
    } else if (prop === 'tablet') {
      armL.rotation.x = -0.82; armR.rotation.x = -0.82;
      const tab = new THREE.Group();
      tab.position.set(0, 1.02 + yOff, 0.36); tab.rotation.x = -0.52;
      tab.add(new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.20, 0.025), tabletBodyMat));
      const scr = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.16, 0.008), tabletGlowMat);
      scr.position.z = 0.015; tab.add(scr);
      pg.add(tab);
    } else if (prop === 'tray') {
      armL.rotation.x = -0.95; armR.rotation.x = -0.95;
      const tr = new THREE.Group();
      tr.position.set(0, 1.00, 0.42);
      tr.add(new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.03, 0.34), woodPropMat));
      const pot = new THREE.Mesh(new THREE.SphereGeometry(0.08, 8, 6), ceramicPropMat);
      pot.position.set(-0.08, 0.08, 0); tr.add(pot);
      const cup1 = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.03, 0.06, 7), ceramicPropMat);
      cup1.position.set(0.10, 0.05, -0.05); tr.add(cup1);
      const cup2 = cup1.clone(); cup2.position.set(0.10, 0.05, 0.06); tr.add(cup2);
      pg.add(tr);
    } else if (prop === 'chef') {
      const sp = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.34, 0.06), chromeNpcMat);
      sp.position.set(0, -0.44, 0.10); sp.rotation.x = Math.PI / 2;
      armR.add(sp);
    } else if (prop === 'book') {
      const bk = new THREE.Group();
      bk.position.set(0, 0.94 + yOff, 0.34); bk.rotation.x = -0.42;
      const pL = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.20, 0.02), bookCoverMat);
      pL.position.x = -0.075; pL.rotation.y = 0.25; bk.add(pL);
      const pR = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.20, 0.02), bookCoverMat);
      pR.position.x = 0.075; pR.rotation.y = -0.25; bk.add(pR);
      const pgW = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.18, 0.015), ceramicPropMat);
      pgW.position.z = 0.012; bk.add(pgW);
      pg.add(bk);
    } else if (prop === 'watering_can') {
      const wc = new THREE.Group();
      wc.position.set(0, -0.42, 0.12);
      wc.add(new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.13, 0.22, 8), waterCanMat));
      const spout = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.032, 0.28, 6), waterCanMat);
      spout.position.set(0, 0.04, 0.18); spout.rotation.x = 1.05; wc.add(spout);
      armR.add(wc);
    } else if (prop === 'clipboard') {
      const cb = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.28, 0.02), woodPropMat);
      cb.position.set(0, -0.40, 0.12); cb.rotation.x = -0.7;
      armL.add(cb); armL.rotation.x = -0.65;
    } else if (prop === 'crate') {
      armL.rotation.x = -0.92; armR.rotation.x = -0.92;
      const cr = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.26, 0.32), getMat(0xc48b48, 0.72));
      cr.position.set(0, 1.00, 0.38); pg.add(cr);
    }

    pg.userData = { legL, legR, seatLegL, seatLegR, armL, armR, headGrp, prop, seated };
    if (parent) parent.add(pg);
    return pg;
  }

  // ---- GROUP A: EXTERIOR & GARDEN (7 NPCs) ----
  const staffGuard = createPerson({ shirt: 0x1e3f36, pants: 0x1c1917, hair: 'dark', isStaff: true, castSh: true, parent: npcExtGrp });
  staffGuard.position.set(-25.70, 0.18, 6.80); staffGuard.rotation.y = -Math.PI / 2;

  const salaSenior1 = createPerson({ shirt: 0xd9a76a, pants: 0x453e38, hair: 'white', bun: true, pose: 'seat', castSh: true, parent: npcExtGrp });
  salaSenior1.position.set(20.95, 0.44, -7.90); salaSenior1.rotation.y = 0.25;

  const salaSenior2 = createPerson({ shirt: 0x6b8e78, pants: 0x2d3533, hair: 'silver', pose: 'seat', castSh: true, parent: npcExtGrp });
  salaSenior2.position.set(22.30, 0.44, -6.35); salaSenior2.rotation.y = -Math.PI / 2 - 0.22;

  const gardenerMesh = createPerson({ shirt: 0x3b6e52, pants: 0x3d352e, hair: 'dark', isStaff: true, prop: 'watering_can', castSh: true, parent: npcExtGrp });
  const walkerSeniorMesh = createPerson({ shirt: 0xc2593a, pants: 0x2f3735, hair: 'white', prop: 'walker', castSh: true, parent: npcExtGrp });
  const fountainSeniorMesh = createPerson({ shirt: 0x8a6d9c, pants: 0x34383b, hair: 'silver', bun: true, castSh: true, parent: npcExtGrp });
  const joggerMesh = createPerson({ shirt: 0xe07a5f, pants: 0x263238, hair: 'dark', castSh: true, parent: npcExtGrp });

  // ---- GROUP B: FLOOR 1 COMMON & OPERATIONS G1-G8 (16 NPCs) ----
  const staffReception = createPerson({ shirt: 0x14332b, pants: 0x1c1917, hair: 'dark', isStaff: true, prop: 'clipboard', parent: npcF1CommonGrp });
  staffReception.position.set(-8.15, 0.35, -2.40); staffReception.rotation.y = -Math.PI / 2;

  const lobbyGuest = createPerson({ shirt: 0x5c7a6b, pants: 0x2f3436, hair: 'dark', pose: 'seat', parent: npcF1CommonGrp });
  lobbyGuest.position.set(-11.65, 0.48, 0.30); lobbyGuest.rotation.y = Math.PI / 2;

  const arrivingRelativeMesh = createPerson({ shirt: 0x4b7485, pants: 0x2c3034, hair: 'dark', castSh: true, parent: npcF1CommonGrp });

  // G3 Smart Command Desk: Nurse & Shift Caregiver Tablet Handover Pair!
  const staffSmartDesk = createPerson({ shirt: 0x3a6b57, pants: 0x1c1917, hair: 'dark', isStaff: true, prop: 'tablet', parent: npcF1CommonGrp });
  staffSmartDesk.position.set(-4.70, 0.35, -0.65); staffSmartDesk.rotation.y = -0.45;
  const staffShiftCaregiver = createPerson({ shirt: 0x214e41, pants: 0x1c1917, hair: 'dark', isStaff: true, prop: 'tablet', parent: npcF1CommonGrp });
  staffShiftCaregiver.position.set(-5.65, 0.35, 0.35); staffShiftCaregiver.rotation.y = 2.45;

  // G4 Rehab Studio: PT + Parallel Bars Senior + Active Recumbent Bike Senior!
  const rehabPT = createPerson({ shirt: 0x2c6e63, pants: 0x1c1917, hair: 'dark', isStaff: true, prop: 'clipboard', parent: npcF1CommonGrp });
  rehabPT.position.set(-9.50, 0.35, -7.35); rehabPT.rotation.y = Math.PI;
  const rehabSenior = createPerson({ shirt: 0xd89660, pants: 0x363a3e, hair: 'white', pose: 'stand', parent: npcF1CommonGrp });
  rehabSenior.userData.armL.rotation.z = 0.42; rehabSenior.userData.armR.rotation.z = -0.42;
  const rehabBikeSenior = createPerson({ shirt: 0x5b8291, pants: 0x2f3538, hair: 'silver', pose: 'seat', parent: npcF1CommonGrp });
  rehabBikeSenior.position.set(-5.58, 0.56, -7.20); rehabBikeSenior.rotation.y = -Math.PI / 2;

  // G7 Commercial Kitchen Chef & Laundry/North Service Gate Receiver!
  const g7ChefMesh = createPerson({ shirt: 0xfaf7f2, pants: 0x26282a, hair: 'dark', isStaff: true, prop: 'chef', parent: npcF1CommonGrp });
  const g7LaundryMesh = createPerson({ shirt: 0x355c52, pants: 0x1e2426, hair: 'dark', isStaff: true, prop: 'crate', castSh: true, parent: npcF1CommonGrp });

  // G2 Wellness & Dining Hall: Synchronized Group Chair-Stretch Instructor + 4 Seniors + Tray Server!
  const g2Instructor = createPerson({ shirt: 0xc2593a, pants: 0x1f2826, hair: 'dark', isStaff: true, parent: npcF1CommonGrp });
  g2Instructor.position.set(8.90, 0.35, -9.30); g2Instructor.rotation.y = 0.0;

  const wellSenior1 = createPerson({ shirt: 0xd98a5f, pants: 0x3b3632, hair: 'silver', bun: true, pose: 'seat', parent: npcF1CommonGrp });
  wellSenior1.position.set(5.99, 0.36, -5.99); wellSenior1.rotation.y = 3 * Math.PI / 4;
  const wellSenior2 = createPerson({ shirt: 0x3d6e80, pants: 0x2b3033, hair: 'white', pose: 'seat', parent: npcF1CommonGrp });
  wellSenior2.position.set(7.61, 0.36, -7.61); wellSenior2.rotation.y = -Math.PI / 4;
  const wellSenior3 = createPerson({ shirt: 0xb8844c, pants: 0x3d3832, hair: 'silver', bun: true, pose: 'seat', parent: npcF1CommonGrp });
  wellSenior3.position.set(10.39, 0.36, -2.21); wellSenior3.rotation.y = Math.PI / 4;
  const wellSenior4 = createPerson({ shirt: 0x60856f, pants: 0x333739, hair: 'white', pose: 'seat', parent: npcF1CommonGrp });
  wellSenior4.position.set(12.01, 0.36, -0.59); wellSenior4.rotation.y = -3 * Math.PI / 4;
  const g2ClassSeniors = [wellSenior1, wellSenior2, wellSenior3, wellSenior4];

  const g2ServerMesh = createPerson({ shirt: 0x3a6b57, pants: 0x1c1917, hair: 'dark', isStaff: true, prop: 'tray', castSh: true, parent: npcF1CommonGrp });

  // G8/U5 Synchronized 2-Story Elevator Pair (Wheelchair Senior + Pushing Caregiver)
  const elevPairGrp = new THREE.Group();
  const elevSenior = createPerson({ shirt: 0xd9a76a, pants: 0x3f3a34, hair: 'silver', bun: true, pose: 'seat', prop: 'wheelchair', parent: null });
  const elevCaregiver = createPerson({ shirt: 0x3a6b57, pants: 0x1c1917, hair: 'dark', isStaff: true, pose: 'stand', parent: null });
  elevSenior.position.set(0, 0, 0.22);
  elevCaregiver.position.set(0, 0, -0.46);
  elevCaregiver.userData.armL.rotation.x = -0.76;
  elevCaregiver.userData.armR.rotation.x = -0.76;
  elevPairGrp.add(elevSenior); elevPairGrp.add(elevCaregiver);
  scene.add(elevPairGrp);

  // ---- GROUP C: FLOOR 1 BEDROOMS G5/G6 (4 NPCs — Layer-Culled in Closed Exterior!) ----
  // G5-2 Single Room (bx=-8.0): Seated Senior reading + Nurse checking vitals with Smart Tablet!
  const f1RoomSenior1 = createPerson({ shirt: 0xc98b5b, pants: 0x3d3834, hair: 'white', bun: true, pose: 'seat', prop: 'book', parent: npcF1BedGrp });
  f1RoomSenior1.position.set(-7.25, 0.44, 10.88); f1RoomSenior1.rotation.y = Math.PI;
  const f1RoomNurse = createPerson({ shirt: 0x215244, pants: 0x1c1917, hair: 'dark', isStaff: true, prop: 'tablet', parent: npcF1BedGrp });
  f1RoomNurse.position.set(-7.25, 0.35, 9.45); f1RoomNurse.rotation.y = 0.0;

  // G6-1 Twin Room (bx=+4.0): 2 Seniors chatting comfortably!
  const f1RoomSenior2 = createPerson({ shirt: 0x5c8070, pants: 0x34383b, hair: 'silver', pose: 'seat', parent: npcF1BedGrp });
  f1RoomSenior2.position.set(3.55, 0.44, 7.65); f1RoomSenior2.rotation.y = 0.0;
  const f1RoomSenior3 = createPerson({ shirt: 0xb6794d, pants: 0x3a3430, hair: 'white', bun: true, pose: 'stand', parent: npcF1BedGrp });
  f1RoomSenior3.position.set(3.95, 0.35, 9.15); f1RoomSenior3.rotation.y = Math.PI - 0.25;

  // ---- GROUP D: FLOOR 2 U1-U5 OPERATIONS, LOUNGE & BEDROOMS (8 NPCs — Hidden in F1 & Closed Exterior!) ----
  const staffF2Desk = createPerson({ shirt: 0x14332b, pants: 0x1c1917, hair: 'dark', isStaff: true, prop: 'tablet', parent: npcF2Grp });
  staffF2Desk.position.set(-12.05, 4.20, 0.0); staffF2Desk.rotation.y = Math.PI / 2;

  // U4 East Reading Lounge & Tea Pantry: 2 Seniors reading books & chatting beside glowing lamp!
  const u4Senior1 = createPerson({ shirt: 0xd9a76a, pants: 0x3f3934, hair: 'white', bun: true, pose: 'seat', prop: 'book', parent: npcF2Grp });
  u4Senior1.position.set(10.12, 4.29, -1.40); u4Senior1.rotation.y = -Math.PI / 2 + 0.35;
  const u4Senior2 = createPerson({ shirt: 0x4c7885, pants: 0x2d3436, hair: 'silver', pose: 'seat', prop: 'book', parent: npcF2Grp });
  u4Senior2.position.set(10.12, 4.29,  1.40); u4Senior2.rotation.y = -Math.PI / 2 - 0.35;

  // U1-2 North Wing Bedroom (bx=-8.0): Seated Senior + Nurse with Smart Tablet!
  const f2RoomSenior1 = createPerson({ shirt: 0xc26c4f, pants: 0x3b3632, hair: 'silver', bun: true, pose: 'seat', parent: npcF2Grp });
  f2RoomSenior1.position.set(-7.25, 4.29, -10.88); f2RoomSenior1.rotation.y = 0.0;
  const f2RoomNurse = createPerson({ shirt: 0x3a6b57, pants: 0x1c1917, hair: 'dark', isStaff: true, prop: 'tablet', parent: npcF2Grp });
  f2RoomNurse.position.set(-7.25, 4.20, -9.45); f2RoomNurse.rotation.y = Math.PI;

  // U2-5 South Wing Bedroom (bx=+8.0): Senior reading in armchair!
  const f2RoomSenior2 = createPerson({ shirt: 0x738f7c, pants: 0x34383b, hair: 'white', pose: 'seat', prop: 'book', parent: npcF2Grp });
  f2RoomSenior2.position.set(7.55, 4.29, 7.65); f2RoomSenior2.rotation.y = 0.0;

  // Floor 2 Corridor Walking Caregiver (with Smart Tablet) + Active Senior strolling North Corridor!
  const f2CaregiverMesh = createPerson({ shirt: 0x2c6352, pants: 0x1c1917, hair: 'dark', isStaff: true, prop: 'tablet', parent: npcF2Grp });
  const f2StrollSeniorMesh = createPerson({ shirt: 0xb88652, pants: 0x35393d, hair: 'white', parent: npcF2Grp });

  // Walking & Activity Waypoint Loops (Zero-Clipping Verified!)
  const agentSpecs = [
    {
      mesh: walkerSeniorMesh, lockArms: true,
      loop: buildWaypointLoop([
        [25.2, 0.11, -13.2, 2.2], [17.2, 0.11, -13.2, 1.5],
        [17.2, 0.11,  -2.2, 2.8], [21.0, 0.11,  -2.2, 3.2], [25.2, 0.11, -2.2, 1.4]
      ], 0.72), offset: 0.0
    },
    {
      mesh: fountainSeniorMesh,
      loop: buildWaypointLoop([
        [17.2, 0.11,  2.4, 2.0], [21.2, 0.11,  2.4, 3.8, false, 0.90, 0.0], // Stops facing SE Fountain watching Koi!
        [25.2, 0.11,  2.4, 1.8], [25.2, 0.11, 13.2, 1.8], [17.2, 0.11, 13.2, 1.6]
      ], 0.92), offset: 5.0
    },
    {
      mesh: gardenerMesh, isGardener: true,
      loop: buildWaypointLoop([
        [16.7, 0.11, -11.5, 4.2, false, 0.95, -Math.PI / 2],
        [16.7, 0.11,  -6.2, 3.6, false, 0.95,  Math.PI / 2],
        [25.3, 0.11, -11.5, 4.0, false, 0.95,  Math.PI / 2],
        [25.3, 0.11,  10.8, 4.2, false, 0.95,  Math.PI / 2],
        [16.7, 0.11,  10.8, 3.8, false, 0.95, -Math.PI / 2]
      ], 0.95), offset: 2.5
    },
    {
      mesh: g2ServerMesh, lockArms: true,
      loop: buildWaypointLoop([
        [ 4.4, 0.35, -7.7, 2.6, false, 1.25, -Math.PI / 2],  // Picks up plated meal at G7 Pass-Through!
        [ 8.9, 0.35, -6.8, 1.8], [ 8.9, 0.35, -1.4, 1.6],
        [13.6, 0.35, -0.2, 0.0], [16.6, 0.35, -0.2, 0.0], [19.8, 0.11, -0.2, 0.0],
        [20.4, 0.11, -4.4, 2.8, false, 1.15, Math.PI],       // Serves tea near NE Thai Sala!
        [19.8, 0.11, -0.2, 0.0], [16.6, 0.35, -0.2, 0.0],
        [13.6, 0.35, -0.2, 0.0], [ 8.9, 0.35, -1.4, 0.0], [ 8.9, 0.35, -6.8, 0.0]
      ], 1.28), offset: 1.5
    },
    {
      mesh: arrivingRelativeMesh, isVisitor: true,
      loop: buildWaypointLoop([
        [-19.8, 0.08,  9.2, 2.5],                            // Walks from South Visitor Parking Bay S2
        [-19.6, 0.08,  3.8, 0.0], [-16.6, 0.35, 3.8, 0.0],
        [-15.0, 0.35,  3.8, 0.0], [-15.0, 0.35,-1.6, 0.0],
        [-10.0, 0.35, -2.4, 4.8, false, 1.15, Math.PI / 2],  // Checks in & chats with G1 Receptionist!
        [-10.2, 0.35,  0.3, 4.6, false, 1.05,-Math.PI / 2],  // Visits & chats with seated Lobby Guest!
        [-15.0, 0.35, -1.6, 0.0], [-15.0, 0.35, 3.8, 0.0],
        [-16.6, 0.35,  3.8, 0.0], [-19.6, 0.08, 3.8, 0.0]
      ], 1.15), offset: 6.0
    },
    {
      mesh: g7ChefMesh, isChef: true,
      loop: buildWaypointLoop([
        [ 1.85, 0.35, -10.45, 4.5, false, 0.90, Math.PI],     // Cooking at 4-burner commercial stove
        [ 0.65, 0.35,  -8.20, 3.4, false, 0.90, Math.PI / 2], // Plating on stainless prep island
        [ 2.75, 0.35,  -7.70, 2.8, false, 0.90, Math.PI / 2], // Placing meal tray on G7->G2 pass-through sill!
        [ 0.65, 0.35,  -8.20, 1.2, false, 0.90, Math.PI]
      ], 0.92), offset: 0.0
    },
    {
      mesh: g7LaundryMesh, lockArms: true,
      loop: buildWaypointLoop([
        [-2.55, 0.35,  -6.30, 3.6, false, 1.05, -Math.PI / 2], // Folding clean towels at bench
        [-2.55, 0.35,  -8.50, 2.8, false, 1.05, -Math.PI / 2], // Checking washer/dryer
        [-0.30, 0.35, -10.80, 0.0, false, 1.10],
        [-0.30, 0.12, -16.60, 0.0, false, 1.10],               // Exits North Service Gate!
        [-0.30, 0.08, -18.30, 4.2, false, 1.05, Math.PI],      // Receives fresh supply crate from Delivery Truck!
        [-0.30, 0.12, -16.60, 0.0, false, 1.10],
        [-0.30, 0.35, -10.80, 0.0, false, 1.10]
      ], 1.12), offset: 3.5
    },
    {
      mesh: rehabSenior, lockArms: true,
      loop: buildWaypointLoop([[-11.0, 0.41, -8.6, 1.2], [-8.1, 0.41, -8.6, 1.2]], 0.52),
      offset: 0.0
    },
    {
      mesh: joggerMesh,
      loop: buildWaypointLoop([[42.2, 0.06, -28.0, 0.6], [42.2, 0.06, 28.0, 0.6]], 1.68),
      offset: 0.0
    },
    {
      mesh: f2CaregiverMesh, lockArms: true,
      loop: buildWaypointLoop([
        [-9.2, 4.20,  0.0, 2.8, false, 1.15, -Math.PI / 2], // Syncs with U3 Floor 2 Care Desk
        [-9.2, 4.20, -2.7, 0.0], [ 8.0, 4.20, -2.7, 0.0],
        [ 8.4, 4.20,  0.0, 3.2, false, 1.10,  Math.PI / 2], // Checks in on seniors in U4 Reading Lounge
        [ 8.0, 4.20,  2.7, 0.0], [-9.2, 4.20,  2.7, 0.0]
      ], 1.12), offset: 1.0
    },
    {
      mesh: f2StrollSeniorMesh,
      loop: buildWaypointLoop([
        [-10.5, 4.20, -3.2, 1.8], [10.5, 4.20, -3.2, 2.2]
      ], 0.78), offset: 4.0
    }
  ];

  // ---------------- 4. 6 SCULPTED LIVING FAUNA GROUPS ----------------
  const fx = 21.2, fz = 6.2;

  // GROUP 4A: 2 SCULPTED ARTICULATED THERAPY DOGS (Golden Retriever + Tri-Color Corgi)
  function createSculptedDog({ furHex, bellyHex, earHex, scale = 1.0, corgi = false }) {
    const dg = new THREE.Group();
    const furM = getMat(furHex, 0.82);
    const belM = getMat(bellyHex, 0.85);
    const earM = getMat(earHex, 0.84);
    const noseM = getMat(0x1b1715, 0.35);

    const legH = corgi ? 0.20 : 0.34;
    const bodyY = legH + 0.18;
    const bodyL = corgi ? 0.68 : 0.78;

    const torso = new THREE.Mesh(new THREE.CapsuleGeometry(0.16, bodyL * 0.52, 5, 8), furM);
    torso.rotation.x = Math.PI / 2; torso.position.set(0, bodyY, 0); torso.castShadow = true; dg.add(torso);
    const chest = new THREE.Mesh(new THREE.SphereGeometry(0.165, 8, 6), belM);
    chest.position.set(0, bodyY - 0.02, bodyL * 0.25); dg.add(chest);

    const headG = new THREE.Group();
    headG.position.set(0, bodyY + 0.18, bodyL * 0.42);
    headG.add(new THREE.Mesh(new THREE.SphereGeometry(0.145, 8, 6), furM));
    const snout = new THREE.Mesh(new THREE.CapsuleGeometry(0.062, 0.10, 4, 6), belM);
    snout.rotation.x = Math.PI / 2; snout.position.set(0, -0.03, 0.15); headG.add(snout);
    const nose = new THREE.Mesh(new THREE.SphereGeometry(0.032, 6, 5), noseM);
    nose.position.set(0, -0.01, 0.23); headG.add(nose);
    [-0.11, 0.11].forEach(ex => {
      if (corgi) {
        const ear = new THREE.Mesh(new THREE.ConeGeometry(0.058, 0.15, 5), earM);
        ear.position.set(ex, 0.14, -0.02); ear.rotation.z = ex > 0 ? -0.25 : 0.25; headG.add(ear);
      } else {
        const ear = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.16, 0.10), earM);
        ear.position.set(ex * 1.15, -0.01, -0.01); ear.rotation.z = ex > 0 ? -0.22 : 0.22; headG.add(ear);
      }
    });
    dg.add(headG);

    const tailPiv = new THREE.Group();
    tailPiv.position.set(0, bodyY + 0.08, -bodyL * 0.40);
    const tailMesh = new THREE.Mesh(new THREE.CapsuleGeometry(0.038, corgi ? 0.08 : 0.28, 4, 6), furM);
    tailMesh.position.set(0, 0.12, -0.10); tailMesh.rotation.x = -0.65;
    tailPiv.add(tailMesh);
    dg.add(tailPiv);

    const legGeoD = new THREE.CylinderGeometry(0.044, 0.036, legH, 6);
    const legs = [];
    [[-0.10, 0.22], [0.10, 0.22], [-0.10, -0.22], [0.10, -0.22]].forEach(([lx, lz]) => {
      const lp = new THREE.Group(); lp.position.set(lx, legH, lz);
      const lm = new THREE.Mesh(legGeoD, belM); lm.position.y = -legH * 0.5; lp.add(lm);
      dg.add(lp); legs.push(lp);
    });

    dg.scale.setScalar(scale);
    dg.userData = { headG, tailPiv, legs };
    scene.add(dg);
    return dg;
  }

  const goldenDog = createSculptedDog({ furHex: 0xdca452, bellyHex: 0xefd09a, earHex: 0xba8238, scale: 1.05, corgi: false });
  const goldenLoop = buildWaypointLoop([
    [18.2, 0.09, -1.6, 2.8, false, 1.45,  Math.PI / 2], // Greets Garden Walker Senior!
    [22.4, 0.09, -1.6, 1.8, false, 1.55],
    [24.4, 0.09,  1.2, 2.2, false, 1.45],
    [18.2, 0.09,  1.2, 1.6, false, 1.50]
  ], 1.50);

  const corgiDog = createSculptedDog({ furHex: 0xc97b3e, bellyHex: 0xf6f0e4, earHex: 0x9b5727, scale: 0.92, corgi: true });
  corgiDog.position.set(17.95, 0.11, -5.05); corgiDog.rotation.y = 0.65;

  // GROUP 4B: 2 SCULPTED THAI CATS (Ginger Tabby napping on bench + Wichienmaat Siamese watching Koi!)
  function createSculptedCat({ bodyHex, pointHex, curled = false }) {
    const cg = new THREE.Group();
    const bMat = getMat(bodyHex, 0.80);
    const pMat = getMat(pointHex, 0.82);

    if (curled) {
      const body = new THREE.Mesh(new THREE.SphereGeometry(0.18, 10, 7), bMat);
      body.scale.set(1.25, 0.68, 0.95); body.position.set(0, 0.12, 0); cg.add(body);
      const headG = new THREE.Group(); headG.position.set(0.14, 0.21, 0.08);
      headG.add(new THREE.Mesh(new THREE.SphereGeometry(0.10, 8, 6), pMat));
      [-0.06, 0.06].forEach(ex => {
        const ear = new THREE.Mesh(new THREE.ConeGeometry(0.038, 0.08, 4), pMat);
        ear.position.set(ex, 0.10, 0); headG.add(ear);
      });
      cg.add(headG);
      const tailPiv = new THREE.Group(); tailPiv.position.set(-0.18, 0.12, -0.02);
      const tail = new THREE.Mesh(new THREE.CapsuleGeometry(0.025, 0.24, 4, 6), pMat);
      tail.rotation.z = Math.PI / 2; tail.position.set(-0.12, 0, 0.08); tailPiv.add(tail);
      cg.add(tailPiv);
      cg.userData = { headG, tailPiv, legs: [] };
    } else {
      const torso = new THREE.Mesh(new THREE.CapsuleGeometry(0.10, 0.30, 5, 8), bMat);
      torso.rotation.x = Math.PI / 2; torso.position.set(0, 0.27, 0); torso.castShadow = true; cg.add(torso);
      const headG = new THREE.Group(); headG.position.set(0, 0.37, 0.22);
      headG.add(new THREE.Mesh(new THREE.SphereGeometry(0.10, 8, 6), pMat));
      [-0.06, 0.06].forEach(ex => {
        const ear = new THREE.Mesh(new THREE.ConeGeometry(0.038, 0.09, 4), pMat);
        ear.position.set(ex, 0.10, -0.01); headG.add(ear);
      });
      cg.add(headG);
      const tailPiv = new THREE.Group(); tailPiv.position.set(0, 0.32, -0.20);
      const t1 = new THREE.Mesh(new THREE.CapsuleGeometry(0.022, 0.24, 4, 6), pMat);
      t1.position.set(0, 0.14, -0.04); t1.rotation.x = -0.28; tailPiv.add(t1);
      cg.add(tailPiv);
      const legs = [];
      const clGeo = new THREE.CylinderGeometry(0.026, 0.022, 0.24, 6);
      [[-0.065, 0.14], [0.065, 0.14], [-0.065, -0.14], [0.065, -0.14]].forEach(([lx, lz]) => {
        const lp = new THREE.Group(); lp.position.set(lx, 0.24, lz);
        const lm = new THREE.Mesh(clGeo, pMat); lm.position.y = -0.12; lp.add(lm);
        cg.add(lp); legs.push(lp);
      });
      cg.userData = { headG, tailPiv, legs };
    }
    scene.add(cg);
    return cg;
  }

  // Ginger Cat curled peacefully on West-North Garden Bench (Blender (16.1, +10.6) -> Three.js (16.1, 0.51, -10.6))
  const gingerCat = createSculptedCat({ bodyHex: 0xde823d, pointHex: 0xec9e58, curled: true });
  gingerCat.position.set(16.10, 0.505, -10.35); gingerCat.rotation.y = 0.55;

  // Thai Wichienmaat Siamese Cat strolling SE Fountain Stone Plaza & gazing at Koi!
  const siameseCat = createSculptedCat({ bodyHex: 0xede5d6, pointHex: 0x45352b, curled: false });
  const siameseLoop = buildWaypointLoop([
    [18.1, 0.11,  6.2, 4.5, false, 0.72,  Math.PI / 2], // Watches Koi inside SE Fountain!
    [21.2, 0.11,  3.1, 3.8, false, 0.72,  0.0],
    [24.3, 0.11,  6.2, 4.2, false, 0.72, -Math.PI / 2],
    [21.2, 0.11,  9.3, 3.6, false, 0.72,  Math.PI]
  ], 0.72);

  // GROUP 4C: 8 COLORFUL SWIMMING KOI FISH INSIDE SE OCTAGONAL LOTUS FOUNTAIN (fx=21.2, fz=6.2, y=0.33)
  const koiColors = [0xf2522e, 0xffc83b, 0xfaf7f2, 0xe84828, 0xffaa24, 0xf2522e, 0xfaf7f2, 0xffc83b];
  const koiBodyGeo = new THREE.SphereGeometry(0.085, 8, 6);
  const koiTailGeo = new THREE.ConeGeometry(0.068, 0.18, 4);
  const koiList = [];
  for (let i = 0; i < 8; i++) {
    const kg = new THREE.Group();
    const kMat = getMat(koiColors[i], 0.25, 0.10);
    const kb = new THREE.Mesh(koiBodyGeo, kMat);
    kb.scale.set(0.72, 0.65, 2.35); kg.add(kb);
    // Decorative dorsal/spot patch for Kohaku/Sanke visual crispness
    const spot = new THREE.Mesh(koiBodyGeo, getMat(i % 2 === 0 ? 0xfaf7f2 : 0xe84522, 0.28));
    spot.scale.set(0.55, 0.50, 0.95); spot.position.set(0, 0.025, 0.04); kg.add(spot);
    const tailPiv = new THREE.Group(); tailPiv.position.set(0, 0, -0.17);
    const kt = new THREE.Mesh(koiTailGeo, kMat);
    kt.rotation.x = Math.PI / 2; kt.scale.set(0.32, 1.0, 1.0); kt.position.z = -0.07;
    tailPiv.add(kt); kg.add(tailPiv);
    scene.add(kg);
    koiList.push({
      grp: kg, tailPiv,
      r: 0.92 + (i % 4) * 0.26,
      dir: (i % 2 === 0) ? 1 : -1,
      speed: 0.34 + (i % 3) * 0.11,
      phase: i * 0.82,
      y: 0.34 + (i % 2) * 0.03
    });
  }

  // GROUP 4D: 5 BUENG KAEN NAKHON LAKESIDE DUCKS (1 Mother Duck + 4 Cute Ducklings + Wake Ripples!)
  function createSculptedDuck(isChick = false) {
    const dg = new THREE.Group();
    const sc = isChick ? 0.52 : 1.0;
    const bodyM = getMat(isChick ? 0xf6d56b : 0xf4efe6, 0.68);
    const headM = getMat(isChick ? 0xf4cc56 : 0x225a44, 0.52);
    const wingM = getMat(isChick ? 0xe8be48 : 0x8f7962, 0.72);
    const billM = getMat(0xe8862a, 0.45);

    const body = new THREE.Mesh(new THREE.SphereGeometry(0.24, 10, 7), bodyM);
    body.scale.set(0.85, 0.65, 1.35); body.position.set(0, 0.10, 0); dg.add(body);
    [-0.17, 0.17].forEach(wx => {
      const wing = new THREE.Mesh(new THREE.SphereGeometry(0.14, 7, 5), wingM);
      wing.scale.set(0.42, 0.68, 1.45); wing.position.set(wx, 0.12, -0.02); dg.add(wing);
    });
    const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.065, 0.085, 0.24, 7), headM);
    neck.position.set(0, 0.24, 0.20); neck.rotation.x = 0.28; dg.add(neck);
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.11, 8, 6), headM);
    head.position.set(0, 0.36, 0.25); dg.add(head);
    const bill = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.04, 0.14), billM);
    bill.position.set(0, 0.33, 0.37); dg.add(bill);
    const tail = new THREE.Mesh(new THREE.ConeGeometry(0.08, 0.16, 5), wingM);
    tail.position.set(0, 0.18, -0.32); tail.rotation.x = -0.85; dg.add(tail);

    dg.scale.setScalar(sc);
    scene.add(dg);
    return dg;
  }

  const duckLoop = buildWaypointLoop([
    [47.5, -0.08,  -8.5, 0], [56.2, -0.08, -7.2, 0],
    [57.5, -0.08,   0.0, 0], [56.2, -0.08,  7.4, 0],
    [47.5, -0.08,   8.8, 0], [46.8, -0.08,  3.5, 0],
    [55.5, -0.08,   3.0, 0], [55.5, -0.08, -3.2, 0],
    [46.8, -0.08,  -3.5, 0]
  ], 1.15);
  const ducks = [0, 1, 2, 3, 4].map(i => ({
    mesh: createSculptedDuck(i > 0),
    lag: i * 0.78
  }));
  const duckWakeMat = new THREE.MeshBasicMaterial({ color: 0xe6fbff, transparent: true, opacity: 0.48, side: THREE.DoubleSide });
  const duckWakeRing = new THREE.Mesh(new THREE.RingGeometry(0.28, 0.36, 18), duckWakeMat);
  duckWakeRing.rotation.x = -Math.PI / 2;
  scene.add(duckWakeRing);

  // GROUP 4E: 10 FLUTTERING TROPICAL BUTTERFLIES (ONLY 2 DRAW CALLS VIA INSTANCEDMESH!)
  const bfCount = 10;
  const bfWingGeo = new THREE.PlaneGeometry(0.22, 0.16);
  bfWingGeo.translate(0.11, 0, 0); // Pivot cleanly at center thorax!
  const bfWingLGeo = new THREE.PlaneGeometry(0.22, 0.16);
  bfWingLGeo.translate(-0.11, 0, 0);
  const bfMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.45, side: THREE.DoubleSide });
  const bfRightInst = new THREE.InstancedMesh(bfWingGeo, bfMat, bfCount);
  const bfLeftInst  = new THREE.InstancedMesh(bfWingLGeo, bfMat, bfCount);
  const bfPalette = [0xf6b83b, 0x4ad2d8, 0xe8724a, 0xf7d768, 0x76d6a6];
  const bfTmpCol = new THREE.Color();
  const butterflies = [];
  for (let i = 0; i < bfCount; i++) {
    bfTmpCol.setHex(bfPalette[i % bfPalette.length]);
    bfRightInst.setColorAt(i, bfTmpCol);
    bfLeftInst.setColorAt(i, bfTmpCol);
    butterflies.push({
      cx: 17.5 + (i % 4) * 2.4,
      cz: -10.5 + i * 2.35,
      rx: 1.6 + (i % 3) * 0.75,
      rz: 1.4 + ((i + 1) % 3) * 0.65,
      cy: 1.15 + (i % 3) * 0.48,
      speed: 0.55 + (i % 4) * 0.14,
      phase: i * 1.17
    });
  }
  if (bfRightInst.instanceColor) bfRightInst.instanceColor.needsUpdate = true;
  if (bfLeftInst.instanceColor) bfLeftInst.instanceColor.needsUpdate = true;
  scene.add(bfRightInst);
  scene.add(bfLeftInst);

  // GROUP 4F: 6 UPGRADED SLEEK SOARING BIRDS + 3 PERCHED HOPPING GARDEN SONGBIRDS!
  const birds = [];
  const birdWhiteMat = getMat(0xfffcf5, 0.55);
  const birdTipMat = getMat(0x2d434a, 0.65);
  const birdBodyGeo = new THREE.ConeGeometry(0.13, 0.62, 6);
  const birdWingGeo = new THREE.BoxGeometry(0.68, 0.032, 0.22);
  for (let i = 0; i < 6; i++) {
    const bg = new THREE.Group();
    const bBody = new THREE.Mesh(birdBodyGeo, birdWhiteMat); bBody.rotation.x = Math.PI / 2; bg.add(bBody);
    const bTail = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.025, 0.20), birdTipMat);
    bTail.position.set(0, 0, -0.34); bg.add(bTail);
    const wingL = new THREE.Group();
    const wLm = new THREE.Mesh(birdWingGeo, birdWhiteMat); wLm.position.x = -0.34; wingL.add(wLm);
    bg.add(wingL);
    const wingR = new THREE.Group();
    const wRm = new THREE.Mesh(birdWingGeo, birdWhiteMat); wRm.position.x =  0.34; wingR.add(wRm);
    bg.add(wingR);
    scene.add(bg);
    birds.push({ grp: bg, wingL, wingR, r: 21 + i * 4.4, y: 18.5 + (i % 3) * 3.2, angle: i * 1.05, speed: 0.36 + i * 0.04 });
  }

  // 3 Perched Songbirds hopping & bobbing on NE Thai Sala Roof Ridge & East Fence Pillars!
  const songbirdSpecs = [
    { x: 21.2, y: 5.58, z: -6.8, color: 0x3b8ea5, yaw: -0.6 }, // On Sala golden lotus finial/eave!
    { x: 27.6, y: 1.94, z: -5.5, color: 0xe2953b, yaw: -1.6 }, // On East fence pillar facing Garden
    { x: 27.6, y: 1.94, z:  5.5, color: 0x52a878, yaw: -1.8 }, // On East fence pillar near Fountain
  ];
  const songbirds = songbirdSpecs.map((sb, idx) => {
    const sg = new THREE.Group();
    const bm = getMat(sb.color, 0.58);
    const body = new THREE.Mesh(new THREE.SphereGeometry(0.10, 7, 6), bm);
    body.scale.set(0.85, 0.90, 1.35); body.position.y = 0.11; sg.add(body);
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.072, 7, 6), getMat(0xfaf7f2, 0.62));
    head.position.set(0, 0.20, 0.09); sg.add(head);
    const beak = new THREE.Mesh(new THREE.ConeGeometry(0.025, 0.08, 4), getMat(0xe89b35, 0.45));
    beak.rotation.x = Math.PI / 2; beak.position.set(0, 0.20, 0.18); sg.add(beak);
    const tail = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.02, 0.18), bm);
    tail.position.set(0, 0.12, -0.16); tail.rotation.x = 0.35; sg.add(tail);
    sg.position.set(sb.x, sb.y, sb.z); sg.rotation.y = sb.yaw;
    scene.add(sg);
    return { grp: sg, baseY: sb.y, baseYaw: sb.yaw, phase: idx * 2.1 };
  });

  // ---------------- 5. LAYER-AWARE VISIBILITY CULLING (FAST MOBILE FPS!) ----------------
  function setLayer(mode) {
    const isF1 = mode === 'f1';
    const isF2 = mode === 'f2';
    const isLift = mode === 'lift_cut';
    npcExtGrp.visible = true;
    npcF1CommonGrp.visible = true;
    npcF1BedGrp.visible = isF1;                    // Show bedroom residents/nurses when Floor 1 is open!
    npcF2Grp.visible = (isF2 || isLift);           // Show Floor 2 lounge/desk/bedroom NPCs only when Floor 2 is open!
  }

  // ---------------- 6. PER-FRAME LIVING WORLD TICK ----------------
  function update(t, dt) {
    // 6A. Vehicles + Barrier Gate Auto-Sense + Reverse & Hazard Lamps
    let gateTrigger = false;
    let nearestGateCarX = -32;
    let nearestGateCarZ = 2.2;

    wpVehicles.forEach(v => {
      const s = sampleWaypointLoop(v.loop, t + v.offset);
      v.mesh.position.set(s.x, s.y, s.z);
      v.mesh.rotation.y = s.yaw;
      const wSpin = s.moving ? (s.rev ? -dt * 5.2 : dt * 5.2) : 0;
      v.mesh.userData.wheelMeshes.forEach(w => { w.rotation.x += wSpin; });
      if (v.mesh.userData.revMeshes.length) {
        const revOn = s.rev ? 2.4 : 0.0;
        v.mesh.userData.revMeshes.forEach(rm => { rm.material.emissiveIntensity = revOn; });
      }
      if (v.mesh.userData.isTruck && v.mesh.userData.hazMeshes.length) {
        const blink = (!s.moving && Math.sin(t * 9.0) > 0) ? 3.2 : 0.18;
        v.mesh.userData.hazMeshes.forEach(hm => { hm.material.emissiveIntensity = blink; });
      }
      if (v.usesGate && s.x >= -33.2 && s.x <= -21.2 && s.z >= -0.8 && s.z <= 5.5) {
        gateTrigger = true;
        nearestGateCarX = s.x;
        nearestGateCarZ = s.z;
      }
    });

    const targetGate = gateTrigger ? 1.0 : 0.0;
    barrierOpenAmt += (targetGate - barrierOpenAmt) * Math.min(1, dt * 4.5);
    barrierPivot.rotation.x = barrierOpenAmt * 1.38;
    barrierBeaconMat.color.setHex(barrierOpenAmt > 0.45 ? 0x45e898 : 0xff5242);
    barrierBeaconMat.emissive.setHex(barrierOpenAmt > 0.45 ? 0x2ad682 : 0xff3b2f);

    // 6B. Guard Salute & Reception Greeting & Smart Desk Handover & G2 Synchronized Wellness Class
    if (barrierOpenAmt > 0.25) {
      staffGuard.rotation.y = Math.atan2(nearestGateCarX - staffGuard.position.x, nearestGateCarZ - staffGuard.position.z);
      staffGuard.userData.armR.rotation.x = -2.35 * barrierOpenAmt; // Crisp Security Guard Salute!
    } else {
      staffGuard.rotation.y = -Math.PI / 2 + Math.sin(t * 0.7) * 0.25;
      staffGuard.userData.armR.rotation.x *= 0.88;
    }

    // Walking & Working Agents
    let visitorAtReception = false;
    let visitorAtLounge = false;
    agentSpecs.forEach((a, idx) => {
      if (!a.mesh.parent || !a.mesh.parent.visible) return;
      const s = sampleWaypointLoop(a.loop, t + a.offset);
      const bob = s.moving ? Math.abs(Math.sin(t * 5.2 + idx)) * 0.04 : 0;
      a.mesh.position.set(s.x, s.y + bob, s.z);
      a.mesh.rotation.y = s.yaw;
      const swing = s.moving ? Math.sin(t * 5.2 + idx) * 0.42 : 0;
      if (a.mesh.userData.legL) {
        a.mesh.userData.legL.rotation.x = swing;
        a.mesh.userData.legR.rotation.x = -swing;
      }
      if (!a.lockArms && a.mesh.userData.prop !== 'walker') {
        if (a.isChef && !s.moving) {
          // Chef actively stirring & plating food!
          a.mesh.userData.armR.rotation.x = -0.95 + Math.sin(t * 6.5) * 0.24;
          a.mesh.userData.armL.rotation.x = -0.58;
        } else if (a.isGardener && !s.moving) {
          // Gardener tilting watering can forward over garden planters!
          a.mesh.userData.armR.rotation.x = -0.92 + Math.sin(t * 2.6) * 0.14;
          a.mesh.userData.armL.rotation.x = -0.20;
        } else {
          a.mesh.userData.armL.rotation.x = -swing * 0.75;
          a.mesh.userData.armR.rotation.x =  swing * 0.75;
        }
      }
      if (a.isVisitor && !s.moving) {
        if (s.z < -1.0) {
          visitorAtReception = true;
          a.mesh.userData.armR.rotation.x = -0.75 + Math.sin(t * 4.0) * 0.18;
        } else if (s.x > -12.0 && s.z > -0.5 && s.z < 1.5) {
          visitorAtLounge = true;
          a.mesh.userData.armR.rotation.x = -0.85 + Math.sin(t * 4.5) * 0.22;
        }
      }
    });

    // G1 Receptionist waves & chats with arriving visitor
    staffReception.rotation.y = visitorAtReception ? -Math.PI / 2 : (-Math.PI / 2 + Math.sin(t * 1.1) * 0.18);
    staffReception.userData.armR.rotation.x = visitorAtReception ? (-1.25 + Math.sin(t * 5.2) * 0.28) : -0.15;
    lobbyGuest.userData.headGrp.rotation.y = visitorAtLounge ? Math.sin(t * 3.0) * 0.22 : Math.sin(t * 0.8) * 0.18;
    lobbyGuest.userData.armR.rotation.x = visitorAtLounge ? (-1.05 + Math.sin(t * 4.2) * 0.22) : -0.58;

    // G3 Nurse-Caregiver Tablet Handover Conversation
    staffSmartDesk.userData.headGrp.rotation.y = Math.sin(t * 1.6) * 0.22;
    staffSmartDesk.userData.headGrp.rotation.x = Math.sin(t * 3.2) * 0.08;
    staffShiftCaregiver.userData.headGrp.rotation.y = Math.sin(t * 1.6 + 1.5) * 0.22;
    staffShiftCaregiver.userData.headGrp.rotation.x = Math.sin(t * 3.2 + 1.4) * 0.08;

    // G4 PT tracking Rehab Senior + Recumbent Bike Senior pedaling!
    rehabPT.rotation.y = Math.PI + (rehabSenior.position.x + 9.5) * 0.25;
    rehabPT.userData.armR.rotation.x = -0.55 + Math.sin(t * 2.8) * 0.18;
    if (rehabBikeSenior.userData.seatLegL) {
      rehabBikeSenior.userData.seatLegL.rotation.x = -0.35 + Math.sin(t * 5.6) * 0.36;
      rehabBikeSenior.userData.seatLegR.rotation.x = -0.35 - Math.sin(t * 5.6) * 0.36;
    }

    // G2 Synchronized Chair-Stretch / Tai Chi Wellness Class (Instructor + 4 Seated Seniors!)
    const classWave = Math.sin(t * 0.35);
    const stretching = classWave > -0.25;
    const stretchPhase = Math.sin(t * 1.9);
    const armLift = stretching ? (-1.45 - stretchPhase * 0.55) : -0.58;
    const armOut  = stretching ? (0.35 + Math.abs(stretchPhase) * 0.28) : 0.05;
    g2Instructor.userData.armL.rotation.x = armLift;
    g2Instructor.userData.armR.rotation.x = armLift;
    g2Instructor.userData.armL.rotation.z = armOut;
    g2Instructor.userData.armR.rotation.z = -armOut;
    g2ClassSeniors.forEach((sn, idx) => {
      const lagLift = stretching ? (-1.30 - Math.sin(t * 1.9 - 0.25 - idx * 0.08) * 0.48) : -0.58;
      sn.userData.armL.rotation.x = lagLift;
      sn.userData.armR.rotation.x = lagLift;
      sn.userData.armL.rotation.z = stretching ? 0.26 : 0.04;
      sn.userData.armR.rotation.z = stretching ? -0.26 : -0.04;
      sn.userData.headGrp.rotation.y = Math.sin(t * 0.9 + idx * 1.4) * 0.18;
    });

    // NE Thai Sala Seniors Interactive Tea Conversation
    const salaTalk = Math.sin(t * 0.9);
    salaSenior1.userData.headGrp.rotation.y = Math.sin(t * 1.2) * 0.22;
    salaSenior1.userData.armR.rotation.x = salaTalk > 0 ? (-0.95 + Math.sin(t * 4.0) * 0.18) : -0.58;
    salaSenior2.userData.headGrp.rotation.y = Math.sin(t * 1.1 + 1.4) * 0.22;
    salaSenior2.userData.armL.rotation.x = salaTalk <= 0 ? (-0.95 + Math.sin(t * 4.0) * 0.18) : -0.58;

    // F1 & F2 Bedroom Vitals-Check & U4 Reading Lounge Interactions (when visible!)
    if (npcF1BedGrp.visible) {
      f1RoomNurse.userData.headGrp.rotation.x = Math.sin(t * 2.4) * 0.10;
      f1RoomSenior1.userData.headGrp.rotation.y = Math.sin(t * 1.1) * 0.18;
      f1RoomSenior2.userData.headGrp.rotation.y = Math.sin(t * 1.3) * 0.20;
      f1RoomSenior3.userData.armR.rotation.x = -0.68 + Math.sin(t * 3.0) * 0.16;
    }
    if (npcF2Grp.visible) {
      staffF2Desk.userData.headGrp.rotation.y = Math.sin(t * 0.9) * 0.24;
      u4Senior1.userData.headGrp.rotation.y = Math.sin(t * 0.9) * 0.18;
      u4Senior2.userData.headGrp.rotation.y = Math.sin(t * 0.9 + 1.8) * 0.18;
      f2RoomNurse.userData.headGrp.rotation.x = Math.sin(t * 2.2) * 0.10;
      f2RoomSenior1.userData.headGrp.rotation.y = Math.sin(t * 1.2) * 0.18;
    }

    // 6C. Sculpted Fauna Animations (Dogs, Cats, Koi, Ducks, Butterflies, Birds)
    // Golden Retriever walking & sitting/wagging
    const gs = sampleWaypointLoop(goldenLoop, t);
    goldenDog.position.set(gs.x, gs.y + (gs.moving ? Math.abs(Math.sin(t * 9.2)) * 0.055 : 0), gs.z);
    goldenDog.rotation.y = gs.yaw;
    goldenDog.userData.tailPiv.rotation.z = Math.sin(t * (gs.moving ? 10 : 15)) * 0.45;
    goldenDog.userData.headG.rotation.y = gs.moving ? 0 : Math.sin(t * 2.2) * 0.26;
    const dgSw = gs.moving ? Math.sin(t * 9.2) * 0.52 : 0;
    goldenDog.userData.legs[0].rotation.x =  dgSw; goldenDog.userData.legs[3].rotation.x =  dgSw;
    goldenDog.userData.legs[1].rotation.x = -dgSw; goldenDog.userData.legs[2].rotation.x = -dgSw;

    // Corgi near NE Thai Sala wagging & hopping playfully
    corgiDog.position.y = 0.11 + Math.max(0, Math.sin(t * 3.8)) * 0.035;
    corgiDog.userData.tailPiv.rotation.z = Math.sin(t * 14) * 0.42;
    corgiDog.userData.headG.rotation.y = Math.sin(t * 1.5) * 0.30;

    // Ginger Cat grooming/tail-flicking + Siamese Cat strolling SE Fountain
    gingerCat.userData.headG.rotation.x = Math.sin(t * 1.8) * 0.12;
    gingerCat.userData.tailPiv.rotation.y = Math.sin(t * 2.2) * 0.32;
    const cs = sampleWaypointLoop(siameseLoop, t);
    siameseCat.position.set(cs.x, cs.y, cs.z);
    siameseCat.rotation.y = cs.yaw;
    siameseCat.userData.tailPiv.rotation.z = Math.sin(t * 3.2) * 0.28;
    const cSw = cs.moving ? Math.sin(t * 7.5) * 0.42 : 0;
    siameseCat.userData.legs[0].rotation.x =  cSw; siameseCat.userData.legs[3].rotation.x =  cSw;
    siameseCat.userData.legs[1].rotation.x = -cSw; siameseCat.userData.legs[2].rotation.x = -cSw;

    // 8 Colorful Koi Fish swimming inside SE Octagonal Lotus Fountain
    koiList.forEach(k => {
      const ang = t * k.speed * k.dir + k.phase;
      const rad = k.r + Math.sin(t * 0.7 + k.phase) * 0.08;
      k.grp.position.set(fx + Math.cos(ang) * rad, k.y, fz + Math.sin(ang) * rad);
      const tx = -Math.sin(ang) * k.dir;
      const tz =  Math.cos(ang) * k.dir;
      k.grp.rotation.y = Math.atan2(tx, tz);
      k.tailPiv.rotation.y = Math.sin(t * 8.5 + k.phase) * 0.46;
    });

    // 5 Bueng Kaen Nakhon Lakeside Ducks + Trailing Wake Ring
    ducks.forEach((dk, idx) => {
      const ds = sampleWaypointLoop(duckLoop, t - dk.lag);
      dk.mesh.position.set(ds.x, ds.y + Math.sin(t * 3.2 + idx) * 0.022, ds.z);
      dk.mesh.rotation.y = ds.yaw;
      dk.mesh.rotation.z = Math.sin(t * 2.8 + idx) * 0.06;
      if (idx === 0) {
        const wp = (t * 0.75) % 1.0;
        duckWakeRing.position.set(ds.x, -0.075, ds.z);
        const ws = 0.7 + wp * 2.8;
        duckWakeRing.scale.set(ws, ws, 1);
        duckWakeMat.opacity = 0.50 * (1.0 - wp);
      }
    });

    // 10 Fluttering Tropical Butterflies (2 InstancedMesh Draw Calls!)
    for (let i = 0; i < bfCount; i++) {
      const bf = butterflies[i];
      const u = t * bf.speed + bf.phase;
      const bx = bf.cx + Math.sin(u) * bf.rx;
      const bz = bf.cz + Math.sin(u * 2.0) * bf.rz * 0.5;
      const by = bf.cy + Math.sin(t * 3.4 + bf.phase) * 0.24;
      const dx = Math.cos(u) * bf.rx;
      const dz = Math.cos(u * 2.0) * bf.rz;
      const yaw = Math.atan2(dx, dz);
      const flap = Math.sin(t * 18.0 + bf.phase) * 0.85;

      dummy.position.set(bx, by, bz);
      dummy.rotation.set(0, yaw, flap);
      dummy.scale.set(1, 1, 1);
      dummy.updateMatrix();
      bfRightInst.setMatrixAt(i, dummy.matrix);

      dummy.rotation.set(0, yaw, -flap);
      dummy.updateMatrix();
      bfLeftInst.setMatrixAt(i, dummy.matrix);
    }
    bfRightInst.instanceMatrix.needsUpdate = true;
    bfLeftInst.instanceMatrix.needsUpdate = true;

    // 6 Soaring Birds + 3 Perched Garden Songbirds
    birds.forEach((b, idx) => {
      b.angle += b.speed * dt;
      const bx = 2 + Math.cos(b.angle) * b.r;
      const bz = Math.sin(b.angle) * (b.r * 0.82);
      b.grp.position.set(bx, b.y + Math.sin(t * 1.8 + idx) * 0.8, bz);
      b.grp.rotation.y = Math.atan2(-Math.sin(b.angle), Math.cos(b.angle));
      const flap = Math.sin(t * 9.5 + idx * 1.4) * 0.52;
      b.wingL.rotation.z = flap;
      b.wingR.rotation.z = -flap;
    });
    songbirds.forEach(sb => {
      const hop = Math.max(0, Math.sin(t * 3.6 + sb.phase) - 0.65) * 0.22;
      sb.grp.position.y = sb.baseY + hop;
      sb.grp.rotation.y = sb.baseYaw + Math.sin(t * 1.9 + sb.phase) * 0.42;
    });
  }

  return {
    elevPairGrp,
    elevCaregiver,
    staffF2Desk,
    setLayer,
    update,
    stats: { npcs: 34, faunaGroups: 6, vehicles: wpVehicles.length + 4 }
  };
}
