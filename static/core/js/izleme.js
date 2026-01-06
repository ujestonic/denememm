const sinavlar = window.AKTIF_SINAVLAR || [];
const baglantilar = {};

const uyariEkle = (sinavId, mesaj) => {
    const kutu = document.getElementById(`ihlaller-${sinavId}`);
    if (!kutu) return;
    const eleman = document.createElement('div');
    eleman.className = 'uyari-kutu';
    eleman.innerText = mesaj;
    kutu.prepend(eleman);
    setTimeout(() => eleman.remove(), 7000);
};

const websocketAc = (sinavId) => {
    const protokol = window.location.protocol === 'https:' ? 'wss' : 'ws';
    const ws = new WebSocket(`${protokol}://${window.location.host}/ws/sinav/${sinavId}/`);
    ws.onmessage = (event) => {
        const veri = JSON.parse(event.data);
        if (veri.tip === 'ihlal') {
            veri.ihlaller.forEach((i) => uyariEkle(sinavId, `${i.aciklama || 'İhlal'} - ${i.tip}`));
        }
    };
    ws.onclose = () => uyariEkle(sinavId, 'Bağlantı kapandı');
    baglantilar[sinavId] = ws;
};

sinavlar.forEach((id) => websocketAc(id));
