import { useState } from 'react';
import {
  View, Text, Image, TouchableOpacity, StyleSheet,
  Alert, ScrollView, ActivityIndicator, Platform,
} from 'react-native';
import * as ImagePicker from 'expo-image-picker';

const API_URL = 'http://192.168.1.105:8000';

const gonder = (form) =>
  new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open('POST', `${API_URL}/analyze`);
    xhr.timeout = 30000;
    xhr.onload = () => {
      if (xhr.status < 200 || xhr.status >= 300) {
        reject(new Error('Sunucu hatası: ' + xhr.status));
        return;
      }
      try {
        resolve(JSON.parse(xhr.responseText));
      } catch {
        reject(new Error('Sunucudan anlaşılmayan bir cevap geldi.'));
      }
    };
    xhr.onerror = () =>
      reject(new Error(
        `Sunucuya ulaşılamadı (${API_URL}). Sunucu açık mı, telefon ve bilgisayar aynı Wi-Fi'da mı?`
      ));
    xhr.ontimeout = () => reject(new Error('Sunucu 30 saniyede cevap vermedi.'));
    xhr.send(form);
  });

const analizEt = async (uri) => {
  const form = new FormData();
  if (Platform.OS === 'web') {
    const blob = await (await fetch(uri)).blob();
    form.append('file', blob, 'tepsi.jpg');
  } else {
    form.append('file', { uri, name: 'tepsi.jpg', type: 'image/jpeg' });
  }
  return gonder(form);
};

const ALERJEN_STIL = {
  kesin: { renk: '#c92a2a', etiket: 'İçerir' },
  bazi_tariflerde: { renk: '#e8590c', etiket: 'Bazı tariflerde' },
  cesitte_bagli: { renk: '#868e96', etiket: 'Çeşide bağlı, personele sorun' },
};

function AlerjenSatiri({ a }) {
  const s = ALERJEN_STIL[a.status] || ALERJEN_STIL.bazi_tariflerde;
  return (
    <View style={st.alerjenSatir}>
      <View style={[st.etiket, { backgroundColor: s.renk }]}>
        <Text style={st.etiketYazi}>{s.etiket}</Text>
      </View>
      <Text style={[st.alerjenAd, { color: s.renk }]}>{a.name}</Text>
    </View>
  );
}

function AdayBilgisi({ c, kategoriGoster }) {
  if (c.missing_in_db) {
    return (
      <View style={st.aday}>
        <Text style={st.yemekAdi}>{c.dish_name} (%{Math.round(c.confidence * 100)})</Text>
        <Text style={st.not}>Bu yemek veritabanında yok; içerik ve alerjen bilgisi verilemiyor.</Text>
      </View>
    );
  }
  return (
    <View style={st.aday}>
      {kategoriGoster && <Text style={st.kategori}>{c.category}</Text>}
      <Text style={st.yemekAdi}>
        {c.dish_name} (%{Math.round(c.confidence * 100)})
      </Text>
      <Text style={st.malzeme}>Tariflerde geçen malzemeler: {c.ingredients.join(', ')}</Text>
      {c.allergens.length > 0 ? (
        <View style={{ marginTop: 6 }}>
          <Text style={st.alerjenBaslik}>⚠️ Olası alerjenler</Text>
          {c.allergens.map((a) => <AlerjenSatiri key={a.no} a={a} />)}
        </View>
      ) : (
        <Text style={st.not}>
          Reçetede kayıtlı alerjen bulunmadı. Bu, "alerjen içermez" anlamına gelmez.
        </Text>
      )}
    </View>
  );
}

function BolgeKarti({ bolge }) {
  if (bolge.status === 'unknown') {
    return (
      <View style={[st.kart, st.gri]}>
        {bolge.category && <Text style={st.kategori}>{bolge.category}</Text>}
        <Text style={st.yemekAdi}>
          ❓ {bolge.category ? `${bolge.category} – yemek tanınamadı` : 'Bu yemek tanınamadı'}
        </Text>
        <Text style={st.not}>
          Alerjen bilgisi üretilmedi. Fotoğrafı daha yakından ve iyi ışıkta tekrar
          çekmeyi deneyin ya da yemekhane personeline danışın.
        </Text>
      </View>
    );
  }

  const belirsiz = bolge.status === 'uncertain';
  const kategoriBelirsiz = bolge.category === 'Kategori belirsiz';

  return (
    <View style={[st.kart, belirsiz && st.sari]}>
      {!kategoriBelirsiz && <Text style={st.kategori}>{bolge.category}</Text>}
      {belirsiz && (
        <Text style={st.uyari}>
          🤔 Emin değilim, şu {bolge.candidates.length} yemekten biri olabilir:
        </Text>
      )}
      {bolge.candidates.map((c, i) => (
        <View key={c.key}>
          {i > 0 && <Text style={st.veya}>— veya —</Text>}
          <AdayBilgisi c={c} kategoriGoster={kategoriBelirsiz} />
        </View>
      ))}
    </View>
  );
}

export default function App() {
  const [foto, setFoto] = useState(null);
  const [sonuc, setSonuc] = useState(null);
  const [yukleniyor, setYukleniyor] = useState(false);

  const kameradanCek = async () => {
    const izin = await ImagePicker.requestCameraPermissionsAsync();
    if (!izin.granted) {
      Alert.alert('Kamera izni gerekli');
      return;
    }
    const r = await ImagePicker.launchCameraAsync({ quality: 0.8 });
    if (!r.canceled) { setFoto(r.assets[0].uri); setSonuc(null); }
  };

  const galeridenSec = async () => {
    const r = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: ['images'], quality: 0.8,
    });
    if (!r.canceled) { setFoto(r.assets[0].uri); setSonuc(null); }
  };

  const analizBaslat = async () => {
    if (yukleniyor) return;
    setYukleniyor(true);
    setSonuc(null);
    try {
      setSonuc(await analizEt(foto));
    } catch (e) {
      Alert.alert('Analiz yapılamadı', e.message || String(e));
    } finally {
      setYukleniyor(false);
    }
  };

  return (
    <ScrollView contentContainerStyle={st.kap}>
      <Text style={st.baslik}>Yemek Tanıma</Text>

      {foto ? (
        <Image source={{ uri: foto }} style={st.foto} />
      ) : (
        <View style={[st.foto, st.bos]}><Text>Tepsi fotoğrafı seç</Text></View>
      )}

      <TouchableOpacity style={st.dugme} onPress={kameradanCek}>
        <Text style={st.dugmeYazi}>📷 Fotoğraf Çek</Text>
      </TouchableOpacity>
      <TouchableOpacity style={st.dugme} onPress={galeridenSec}>
        <Text style={st.dugmeYazi}>🖼️ Galeriden Seç</Text>
      </TouchableOpacity>

      {foto && (
        <TouchableOpacity style={[st.dugme, st.yesil]} onPress={analizBaslat}>
          <Text style={st.dugmeYazi}>🔍 Analiz Et</Text>
        </TouchableOpacity>
      )}

      {yukleniyor && <ActivityIndicator size="large" style={{ marginTop: 20 }} />}

      {sonuc && (
        <View style={{ width: '100%', marginTop: 20 }}>
          <Text style={st.altBaslik}>Analiz Sonuçları</Text>
          {sonuc.regions.map((b, i) => <BolgeKarti key={i} bolge={b} />)}
          <Text style={st.not}>
            Alerjen bilgisi görüntüden doğrudan tespit edilmemiştir; tanınan yemeğin
            internetten derlenen reçetesiyle eşleştirilerek üretilmiş bir bilgilendirmedir.
            Yemekhanedeki gerçek içerik farklı olabilir. Kesin bilgi için yemekhane
            personeline danışın.
          </Text>
        </View>
      )}
    </ScrollView>
  );
}

const st = StyleSheet.create({
  kap: { alignItems: 'center', backgroundColor: '#fff', padding: 20, paddingTop: 60 },
  baslik: { fontSize: 24, fontWeight: 'bold', marginBottom: 20 },
  altBaslik: { fontSize: 20, fontWeight: 'bold', marginBottom: 10 },
  foto: { width: 300, height: 300, borderRadius: 12, marginBottom: 20 },
  bos: { backgroundColor: '#eee', alignItems: 'center', justifyContent: 'center' },
  dugme: { backgroundColor: '#3b5bdb', padding: 14, borderRadius: 10, marginTop: 10, width: 220, alignItems: 'center' },
  yesil: { backgroundColor: '#2f9e44' },
  dugmeYazi: { color: '#fff', fontSize: 16 },
  kart: { backgroundColor: '#f1f3f5', borderRadius: 10, padding: 14, marginBottom: 12 },
  sari: { backgroundColor: '#fff3bf' },
  gri: { backgroundColor: '#dee2e6' },
  kategori: { fontSize: 13, color: '#495057', marginBottom: 4 },
  yemekAdi: { fontSize: 17, fontWeight: 'bold', marginBottom: 4 },
  aday: { marginTop: 6 },
  uyari: { fontWeight: 'bold', color: '#e67700' },
  malzeme: { fontSize: 14, color: '#212529' },
  alerjenBaslik: { fontWeight: 'bold', color: '#c92a2a', marginBottom: 4 },
  alerjenSatir: { flexDirection: 'row', alignItems: 'center', marginTop: 4 },
  etiket: { borderRadius: 6, paddingHorizontal: 6, paddingVertical: 2, marginRight: 8 },
  etiketYazi: { color: '#fff', fontSize: 11, fontWeight: 'bold' },
  alerjenAd: { fontSize: 14, fontWeight: 'bold', flexShrink: 1 },
  veya: { textAlign: 'center', color: '#868e96', marginVertical: 6 },
  not: { fontSize: 12, color: '#495057', marginTop: 4 },
});