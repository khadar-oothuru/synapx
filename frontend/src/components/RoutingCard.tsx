import React from 'react';
import { RouteType, RouteInfo } from '../types';
import { 
  Zap, 
  Eye, 
  Search, 
  UserCheck, 
  FileText,
  AlertTriangle,
  CheckCircle
} from 'lucide-react';

interface RoutingCardProps {
  route: RouteType;
  reasoning: string;
  flags: string[];
  priority: number;
  completenessScore: number;
}

const routeConfig: Record<RouteType, RouteInfo> = {
  fast_track: {
    name: 'Fast Track',
    color: 'green',
    bgColor: 'bg-green-100',
    textColor: 'text-green-800',
    icon: 'zap',
    description: 'Expedited processing for low-value claims',
  },
  manual_review: {
    name: 'Manual Review',
    color: 'yellow',
    bgColor: 'bg-yellow-100',
    textColor: 'text-yellow-800',
    icon: 'eye',
    description: 'Requires human review to complete missing information',
  },
  investigation: {
    name: 'Investigation',
    color: 'red',
    bgColor: 'bg-red-100',
    textColor: 'text-red-800',
    icon: 'search',
    description: 'Flagged for Special Investigation Unit review',
  },
  specialist_queue: {
    name: 'Specialist Queue',
    color: 'blue',
    bgColor: 'bg-blue-100',
    textColor: 'text-blue-800',
    icon: 'user',
    description: 'Routed to specialized claims adjuster',
  },
  standard_processing: {
    name: 'Standard Processing',
    color: 'gray',
    bgColor: 'bg-gray-100',
    textColor: 'text-gray-800',
    icon: 'file',
    description: 'Normal claims processing workflow',
  },
};

const iconMap: Record<string, React.ReactNode> = {
  zap: <Zap className="h-6 w-6" />,
  eye: <Eye className="h-6 w-6" />,
  search: <Search className="h-6 w-6" />,
  user: <UserCheck className="h-6 w-6" />,
  file: <FileText className="h-6 w-6" />,
};

export function RoutingCard({ 
  route, 
  reasoning, 
  flags, 
  priority, 
  completenessScore 
}: RoutingCardProps) {
  const config = routeConfig[route] || routeConfig.standard_processing;

  return (
    <div className={`rounded-lg border-2 border-${config.color}-200 overflow-hidden`}>
      {/* Header */}
      <div className={`${config.bgColor} px-4 py-3 flex items-center justify-between`}>
        <div className="flex items-center gap-3">
          <div className={config.textColor}>
            {iconMap[config.icon]}
          </div>
          <div>
            <h3 className={`font-bold text-lg ${config.textColor}`}>
              {config.name}
            </h3>
            <p className="text-sm text-gray-600">{config.description}</p>
          </div>
        </div>
        <div className="text-right">
          <div className="text-sm text-gray-500">Priority</div>
          <div className={`font-bold text-xl ${config.textColor}`}>{priority}</div>
        </div>
      </div>

      {/* Body */}
      <div className="p-4 bg-white">
        {/* Reasoning */}
        <div className="mb-4">
          <h4 className="text-sm font-medium text-gray-500 mb-1">Routing Decision</h4>
          <p className="text-gray-700">{reasoning}</p>
        </div>

        {/* Completeness Score */}
        <div className="mb-4">
          <div className="flex items-center justify-between mb-1">
            <h4 className="text-sm font-medium text-gray-500">Completeness</h4>
            <span className="text-sm font-medium text-gray-700">
              {completenessScore.toFixed(0)}%
            </span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div
              className={`h-2 rounded-full transition-all duration-500 ${
                completenessScore >= 80 
                  ? 'bg-green-500' 
                  : completenessScore >= 50 
                    ? 'bg-yellow-500' 
                    : 'bg-red-500'
              }`}
              style={{ width: `${completenessScore}%` }}
            />
          </div>
        </div>

        {/* Flags */}
        {flags.length > 0 && (
          <div>
            <h4 className="text-sm font-medium text-gray-500 mb-2">Flags</h4>
            <div className="flex flex-wrap gap-2">
              {flags.map((flag, index) => (
                <span
                  key={index}
                  className="inline-flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-700"
                >
                  {flag.includes('fraud') || flag.includes('alert') ? (
                    <AlertTriangle className="h-3 w-3 text-red-500" />
                  ) : (
                    <CheckCircle className="h-3 w-3 text-gray-400" />
                  )}
                  {flag.replace(/_/g, ' ')}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
