import React from 'react';

type ButtonProps = React.ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: 'primary' | 'link' | 'accent1' | 'accent2' | 'accent3' | 'accent4';
};

export const Button: React.FC<ButtonProps> = ({
  variant = 'primary',
  className = '',
  children,
  ...rest
}) => {
  const base = 'inline-flex items-center px-4 py-2 rounded font-medium';
  const variants: Record<string, string> = {
    primary: 'bg-primary text-white hover:brightness-110',
    link: 'bg-link text-white hover:brightness-110',
    accent1: 'bg-accent-1 text-black hover:brightness-110',
    accent2: 'bg-accent-2 text-black hover:brightness-110',
    accent3: 'bg-accent-3 text-white hover:brightness-110',
    accent4: 'bg-accent-4 text-black hover:brightness-110',
  };
  return (
    <button className={`${base} ${variants[variant]} ${className}`} {...rest}>
      {children}
    </button>
  );
};

