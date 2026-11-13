"use client";

import { Camera, ImageOff, Upload, X } from "lucide-react";
import Image from "next/image";
import { useEffect, useRef, useState, type DragEvent } from "react";

import { photoUrl } from "@/lib/api";

const MAX_BYTES = 8 * 1024 * 1024;
const TYPES = ["image/jpeg", "image/png", "image/webp"];

/** Meal photo: the dataset photo for the chosen meal, or the user's own upload. */
export function PhotoInput({
  datasetPhoto,
  useDataset,
  onUseDatasetChange,
  onChange,
}: {
  datasetPhoto: string | null;
  useDataset: boolean;
  onUseDatasetChange: (v: boolean) => void;
  onChange: (file: File | null) => void;
}) {
  const [preview, setPreview] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [dragging, setDragging] = useState(false);
  const input = useRef<HTMLInputElement>(null);

  useEffect(() => () => {
    if (preview) URL.revokeObjectURL(preview);
  }, [preview]);

  function accept(file: File | undefined) {
    if (!file) return;
    if (!TYPES.includes(file.type)) return setError("Use a JPEG, PNG or WebP photo.");
    if (file.size > MAX_BYTES) return setError("The photo is larger than 8 MB.");
    setError(null);
    setPreview(URL.createObjectURL(file));
    onChange(file);
  }

  function clear() {
    setPreview(null);
    onChange(null);
    if (input.current) input.current.value = "";
  }

  const onDrop = (e: DragEvent) => {
    e.preventDefault();
    setDragging(false);
    accept(e.dataTransfer.files[0]);
  };

  const shown = preview ?? (useDataset && datasetPhoto ? photoUrl(datasetPhoto) : null);

  return (
    <div>
      <div className="mb-1.5 flex items-center justify-between">
        <span className="text-sm font-medium text-slate-700">Meal photo</span>
        {!preview && datasetPhoto && (
          <label className="flex items-center gap-1.5 text-xs text-slate-500">
            <input type="checkbox" checked={useDataset} onChange={(e) => onUseDatasetChange(e.target.checked)} />
            use the dataset photo
          </label>
        )}
      </div>
      {shown ? (
        <div className="relative overflow-hidden rounded-xl border border-slate-200 bg-slate-100">
          <Image src={shown} alt="Meal photo" width={480} height={320} unoptimized className="h-40 w-full object-cover" />
          <span className="absolute bottom-2 left-2 rounded-md bg-black/60 px-2 py-0.5 text-xs text-white">
            {preview ? "Your photo" : "CGMacros photo"}
          </span>
          <div className="absolute right-2 top-2 flex gap-1">
            <button type="button" onClick={() => input.current?.click()} className="rounded-lg bg-white/90 p-1.5 text-slate-700 shadow hover:bg-white" aria-label="Replace photo">
              <Upload className="size-4" />
            </button>
            <button type="button" onClick={() => (preview ? clear() : onUseDatasetChange(false))}
              className="rounded-lg bg-white/90 p-1.5 text-slate-700 shadow hover:bg-white" aria-label="Remove photo">
              <X className="size-4" />
            </button>
          </div>
        </div>
      ) : (
        <button type="button" onClick={() => input.current?.click()}
          onDragOver={(e) => { e.preventDefault(); setDragging(true); }} onDragLeave={() => setDragging(false)} onDrop={onDrop}
          className={`flex h-28 w-full flex-col items-center justify-center gap-1 rounded-xl border-2 border-dashed text-sm transition-colors ${dragging ? "border-navy-500 bg-navy-50" : "border-slate-300 text-slate-500 hover:border-slate-400"}`}>
          {datasetPhoto ? <ImageOff className="size-5" aria-hidden /> : <Camera className="size-5" aria-hidden />}
          <span>Drop a meal photo or click to choose</span>
        </button>
      )}
      <input ref={input} type="file" accept={TYPES.join(",")} className="sr-only" tabIndex={-1}
        onChange={(e) => accept(e.target.files?.[0])} aria-label="Upload a meal photo" />
      {error && <p className="mt-1 text-xs text-red-600">{error}</p>}
    </div>
  );
}
