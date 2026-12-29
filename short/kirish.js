import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import qur from './sahna.js';
import { ishga } from './dvigatel.js';
import vaqt from './vaqt.json' with { type: 'json' };
const yukla = f => new GLTFLoader().loadAsync('./model/' + f), [tepa, past] = await Promise.all([yukla('f35b.glb'), yukla('f35b_gear_down.glb')]);
ishga(o => qur({ ...o, tepa: tepa.scene, past: past.scene }), vaqt);
