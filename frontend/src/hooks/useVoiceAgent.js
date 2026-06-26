import { useState, useRef, useCallback } from "react";

export function useVoiceAgent(websocketUrl = "ws://localhost:3001") {
  const [status, setStatus] = useState("Idle");

  const socketRef = useRef(null);
  const audioCtxRef = useRef(null);
  const streamRef = useRef(null);
  const processorRef = useRef(null);

  const startMicrophone = async () => {
    try {
      streamRef.current = await navigator.mediaDevices.getUserMedia({
        audio: true,
      });
      console.log("🎤 Microphone permission granted!");

      audioCtxRef.current = new AudioContext({
        sampleRate: 16000,
      });

      const source = audioCtxRef.current.createMediaStreamSource(streamRef.current);
      processorRef.current = audioCtxRef.current.createScriptProcessor(4096, 1, 1);

      source.connect(processorRef.current);
      processorRef.current.connect(audioCtxRef.current.destination);

      processorRef.current.onaudioprocess = (e) => {
        if (!socketRef.current || socketRef.current.readyState !== WebSocket.OPEN) {
          return;
        }

        const input = e.inputBuffer.getChannelData(0);
        const pcm16 = new Int16Array(input.length);

        for (let i = 0; i < input.length; i++) {
          const sample = Math.max(-1, Math.min(1, input[i]));
          pcm16[i] = sample < 0 ? sample * 0x8000 : sample * 0x7fff;
        }

        const bytes = new Uint8Array(pcm16.buffer);
        let binary = "";
        for (let i = 0; i < bytes.length; i++) {
          binary += String.fromCharCode(bytes[i]);
        }

        const base64Audio = btoa(binary);

        socketRef.current.send(
          JSON.stringify({
            realtimeInput: {
              audio: {
                data: base64Audio,
                mimeType: "audio/pcm;rate=16000",
              },
            },
          })
        );
      };
    } catch (err) {
      console.error("Microphone Error:", err);
      setStatus("Idle");
    }
  };

  const startCall = useCallback(() => {
    setStatus("Connecting");

    socketRef.current = new WebSocket(websocketUrl);

    socketRef.current.onopen = async () => {
      console.log("✅ Connected to voice backend!");
      setStatus("Live");
      await startMicrophone();
    };

    socketRef.current.onmessage = async (event) => {
        if (event.data instanceof Blob) {
            // If the backend streams binary audio, we decode and play it
            const arrayBuffer = await event.data.arrayBuffer();
            if (audioCtxRef.current && audioCtxRef.current.state === "running") {
                audioCtxRef.current.decodeAudioData(arrayBuffer, (buffer) => {
                    const source = audioCtxRef.current.createBufferSource();
                    source.buffer = buffer;
                    source.connect(audioCtxRef.current.destination);
                    source.start(0);
                });
            }
        } else {
            console.log("📨 Message from backend:", event.data);
        }
    };

    socketRef.current.onerror = (err) => {
      console.error("❌ WebSocket Error:", err);
      setStatus("Idle");
    };

    socketRef.current.onclose = () => {
      console.log("🔌 Connection Closed");
      setStatus("Idle");
    };
  }, [websocketUrl]);

  const endCall = useCallback(() => {
    processorRef.current?.disconnect();
    streamRef.current?.getTracks().forEach((track) => track.stop());
    audioCtxRef.current?.close();
    socketRef.current?.close();
    setStatus("Idle");
  }, []);

  return { status, startCall, endCall };
}
