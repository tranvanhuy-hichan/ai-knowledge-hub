import Image from 'next/image';

export function Brand() {
  return (
    <span className="brand">
      <Image src="/icon.svg" alt="" width={36} height={36} unoptimized />
      Knowledge Hub
    </span>
  );
}
