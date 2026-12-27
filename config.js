// अपनी होस्टिंग पर चाहो तो यहाँ बदलो. कुछ ना बदलो तब भी दोस्तों वाला मोड चलता है।
window.JHILMIL_CONFIG = {
  // दोस्तों को आपस में मिलाने वाला मुफ़्त सर्वर (PeerJS cloud). बातचीत और खेल सीधे फ़ोन से फ़ोन जाता है।
  signal: 'wss://0.peerjs.com/peerjs?key=peerjs',
  // STUN (सीधा रास्ता ढूँढने के लिए) + TURN (जब सीधा रास्ता न बने, तब सर्वर से रिले)। TURN की जानकारी metered.ca से।
  ice: [
    { urls: ['stun:stun.l.google.com:19302', 'stun:stun.relay.metered.ca:80'] },
    {
      urls: ['turn:global.relay.metered.ca:80', 'turn:global.relay.metered.ca:80?transport=tcp'],
      username: '2e69aefdd9b19bea569bddbd',
      credential: 'z2GBzNpVmxYI0i53'
    }
  ]
};
