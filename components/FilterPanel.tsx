"use client";

import { Category } from "@/types/contact";

interface FilterPanelProps {
  selected: Category | "All";
  onChange: (value: Category | "All") => void;
}

const categories: (Category | "All")[] = ["All", "Family", "Friends", "Work", "Other"];

export default function FilterPanel({ selected, onChange }: FilterPanelProps) {
  return (
    <div className="flex gap-2 overflow-x-auto pb-1">
      {categories.map((category) => (
        <button
          key={category}
          onClick={() => onChange(category)}
          className={`shrink-0 rounded-full px-3 py-1 text-sm transition-colors focus-visible:outline focus-visible:outline-2 focus-visible:outline-slate-400 ${
            selected === category ? "bg-slate-800 text-white" : "bg-slate-100 text-slate-600 hover:bg-slate-200"
          }`}
        >
          {category}
        </button>
      ))}
    </div>
  );
}
