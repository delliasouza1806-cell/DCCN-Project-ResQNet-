import React from 'react';
import type { LucideIcon } from 'lucide-react';

interface CardProps {
  title?: string;
  icon?: LucideIcon;
  accent?: 'cyan' | 'green' | 'orange' | 'red' | 'blue';
  children: React.ReactNode;
  className?: string;
  noPadding?: boolean;
}

const accentBorderMap: Record<string, string> = {
  cyan: 'border-t-accent-cyan',
  green: 'border-t-accent-green',
  orange: 'border-t-accent-orange',
  red: 'border-t-accent-red',
  blue: 'border-t-accent-blue',
};

const accentTextMap: Record<string, string> = {
  cyan: 'text-accent-cyan',
  green: 'text-accent-green',
  orange: 'text-accent-orange',
  red: 'text-accent-red',
  blue: 'text-accent-blue',
};

export const Card: React.FC<CardProps> = ({
  title,
  icon: Icon,
  accent,
  children,
  className = '',
  noPadding = false,
}) => {
  return (
    <div
      className={`bg-noc-card border border-noc-border rounded-xl ${
        accent ? `border-t-2 ${accentBorderMap[accent]}` : ''
      } ${className}`}
    >
      {title && (
        <div className="flex items-center gap-2 px-5 py-3.5 border-b border-noc-border">
          {Icon && (
            <Icon
              size={18}
              className={accent ? accentTextMap[accent] : 'text-gray-400'}
            />
          )}
          <h3 className="text-sm font-semibold text-gray-200">{title}</h3>
        </div>
      )}
      <div className={noPadding ? '' : 'p-5'}>{children}</div>
    </div>
  );
};
