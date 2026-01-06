const video = document.getElementById('kamera');
const kameraAc = document.getElementById('kameraAc');
const kameraKapat = document.getElementById('kameraKapat');
const uyariAlan = document.getElementById('anlikUyari');

let mediaStream = null;
let ws = null;
let gonderimAraligi = null;
let kimlikGonderildi = false;

const websocketBaslat = () => {
    if (!window.SINAV_ID) return;
    const protokol = window.location.protocol === 'https:' ? 'wss' : 'ws';
    ws = new WebSocket(`${protokol}://${window.location.host}/ws/sinav/${window.SINAV_ID}/`);
    ws.onmessage = (event) => {
        const veri = JSON.parse(event.data);
        if (veri.tip === 'ihlal') {
            veri.ihlaller.forEach((i) => uyariGoster(i.aciklama || 'İhlal Tespit Edildi'));
        }
    };
    ws.onclose = () => {
        uyariGoster('WebSocket bağlantısı kapandı', true);
    };
};

const uyariGoster = (mesaj, hata = false) => {
    if (!uyariAlan) return;
    const kutu = document.createElement('div');
    kutu.className = `uyari-kutu ${hata ? 'hata' : 'uyari'}`;
    kutu.innerText = mesaj;
    uyariAlan.prepend(kutu);
    setTimeout(() => kutu.remove(), 5000);
};

const kameraAcHandler = async () => {
    try {
        mediaStream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
        video.srcObject = mediaStream;
        websocketBaslat();
        kimlikGonderildi = false;
        gonderimAraligi = setInterval(kareGonder, 500);
        uyariGoster('Kamera açıldı ve gözetim başladı.');
    } catch (err) {
        uyariGoster('Kameraya erişilemedi: ' + err.message, true);
    }
};

const kameraKapatHandler = () => {
    if (mediaStream) {
        mediaStream.getTracks().forEach((t) => t.stop());
        mediaStream = null;
    }
    if (gonderimAraligi) {
        clearInterval(gonderimAraligi);
        gonderimAraligi = null;
    }
    if (ws) {
        ws.close();
        ws = null;
    }
    uyariGoster('Kamera kapatıldı.', true);
};

const kareGonder = () => {
    if (!mediaStream || !ws || ws.readyState !== WebSocket.OPEN) return;
    const canvas = document.createElement('canvas');
    canvas.width = video.videoWidth || 640;
    canvas.height = video.videoHeight || 480;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
    const dataUrl = canvas.toDataURL('image/png');
    const payload = { frame: dataUrl };
    if (!kimlikGonderildi) {
        payload.kimlik = dataUrl;
        kimlikGonderildi = true;
    }
    ws.send(JSON.stringify(payload));
};

if (kameraAc) kameraAc.addEventListener('click', kameraAcHandler);
if (kameraKapat) kameraKapat.addEventListener('click', kameraKapatHandler);
