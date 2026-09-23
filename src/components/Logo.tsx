export default function Logo({ className }: { className?: string }) {
  return (
    <span className={"font-black tracking-tight " + (className || "")}>
      ATEL<span className="text-brand">.</span>DIGITAL
    </span>
  );
}
