"use client";

import { Mic, Square, Trash2, Upload } from "lucide-react";
import { useEffect, useRef, useState } from "react";

import { Button } from "@/components/ui";

const MAX_SECONDS = 60;
const MAX_BYTES = 10 * 1024 * 1024;

function pickMimeType(): string | undefined {
  if (typeof MediaRecorder === "undefined") return undefined;
  return ["audio/webm;codecs=opus", "audio/webm", "audio/mp4", "audio/ogg"].find((t) => MediaRecorder.isTypeSupported(t));
}

/** Records a voice note in the browser (MediaRecorder) or accepts an audio file. */
export function VoiceRecorder({ scenarioVoice, onChange }: { scenarioVoice: boolean; onChange: (file: File | null) => void }) {
  const [state, setState] = useState<"idle" | "recording" | "ready">("idle");
  const [seconds, setSeconds] = useState(0);
  const [url, setUrl] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const recorder = useRef<MediaRecorder | null>(null);
  const timer = useRef<ReturnType<typeof setInterval> | null>(null);
  const fileInput = useRef<HTMLInputElement>(null);

  useEffect(() => () => {
    if (url) URL.revokeObjectURL(url);
  }, [url]);

  useEffect(() => () => {
    if (timer.current) clearInterval(timer.current);
    recorder.current?.stream.getTracks().forEach((t) => t.stop());
  }, []);

  function acceptFile(file: File) {
    if (file.size > MAX_BYTES) return setError("The recording is larger than 10 MB.");
    setError(null);
    setUrl(URL.createObjectURL(file));
    setState("ready");
    onChange(file);
  }

  async function start() {
    setError(null);
    if (!navigator.mediaDevices?.getUserMedia) return setError("This browser cannot record audio. Upload a file instead.");
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mimeType = pickMimeType();
      const rec = new MediaRecorder(stream, mimeType ? { mimeType } : undefined);
      const chunks: Blob[] = [];
      rec.ondataavailable = (e) => e.data.size && chunks.push(e.data);
      rec.onstop = () => {
        stream.getTracks().forEach((t) => t.stop());
        if (timer.current) clearInterval(timer.current);
        const type = rec.mimeType || mimeType || "audio/webm";
        const ext = type.includes("mp4") ? "m4a" : type.includes("ogg") ? "ogg" : "webm";
        acceptFile(new File(chunks, `voice-note.${ext}`, { type }));
      };
      recorder.current = rec;
      rec.start();
      setSeconds(0);
      setState("recording");
      let elapsed = 0;
      timer.current = setInterval(() => {
        elapsed += 1;
        setSeconds(elapsed);
        if (elapsed >= MAX_SECONDS && rec.state === "recording") rec.stop();
      }, 1000);
    } catch {
      setError("Microphone access was blocked. Allow it in the browser, or upload a file.");
    }
  }

  function stop() {
    if (recorder.current?.state === "recording") recorder.current.stop();
  }

  function discard() {
    setUrl(null);
    setState("idle");
    onChange(null);
    if (fileInput.current) fileInput.current.value = "";
  }

  return (
    <div>
      <span className="mb-1.5 block text-sm font-medium text-slate-700">Voice note</span>
      <div className="rounded-xl border border-slate-200 p-3">
        {state === "ready" && url ? (
          <div className="flex items-center gap-2">
            <audio controls src={url} className="h-9 min-w-0 flex-1" />
            <Button type="button" variant="ghost" size="sm" onClick={discard} aria-label="Discard voice note" icon={<Trash2 className="size-4" />} />
          </div>
        ) : state === "recording" ? (
          <div className="flex items-center justify-between">
            <span className="flex items-center gap-2 text-sm text-red-600">
              <span className="size-2 animate-pulse rounded-full bg-red-600" /> Recording… {seconds}s / {MAX_SECONDS}s
            </span>
            <Button type="button" variant="danger" size="sm" onClick={stop} icon={<Square className="size-3.5" />}>Stop</Button>
          </div>
        ) : (
          <div className="flex flex-wrap items-center gap-2">
            <Button type="button" variant="secondary" size="sm" onClick={start} icon={<Mic className="size-4" />}>Record</Button>
            <Button type="button" variant="ghost" size="sm" onClick={() => fileInput.current?.click()} icon={<Upload className="size-4" />}>Upload</Button>
            {scenarioVoice && <span className="text-xs text-slate-500">The scenario&apos;s voice note will be used.</span>}
          </div>
        )}
      </div>
      <input ref={fileInput} type="file" accept="audio/*" className="sr-only" tabIndex={-1} aria-label="Upload a voice note"
        onChange={(e) => e.target.files?.[0] && acceptFile(e.target.files[0])} />
      {error && <p className="mt-1 text-xs text-red-600">{error}</p>}
    </div>
  );
}
