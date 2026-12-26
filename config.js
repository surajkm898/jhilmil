// अपनी होस्टिंग पर चाहो तो यहाँ बदलो. कुछ ना बदलो तब भी दोस्तों वाला मोड चलता है।
window.JHILMIL_CONFIG = {
  // दोस्तों को आपस में मिलाने वाला मुफ़्त सर्वर (PeerJS cloud). बातचीत और खेल सीधे फ़ोन से फ़ोन जाता है।
  signal: 'wss://0.peerjs.com/peerjs?key=peerjs',
  // कुछ मोबाइल नेटवर्क पर सीधा कनेक्शन नहीं बनता। तब अपना TURN सर्वर यहाँ जोड़ो:
  // { urls: 'turn:tumhara-server:3478', username: 'naam', credential: 'password' }
  ice: [{ urls: ['stun:stun.l.google.com:19302', 'stun:stun.cloudflare.com:3478'] }]
};
