import React from 'react';
import { ExtractedFields } from '../types';
import { 
  User, 
  FileText, 
  Calendar, 
  MapPin, 
  Car, 
  DollarSign,
  Phone,
  Mail,
  AlertCircle
} from 'lucide-react';

interface ExtractedDataViewProps {
  data: ExtractedFields;
  missingFields: string[];
}

export function ExtractedDataView({ data, missingFields }: ExtractedDataViewProps) {
  const formatCurrency = (value: number | null) => {
    if (value === null) return 'N/A';
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(value);
  };

  const renderField = (label: string, value: string | number | null, isMissing: boolean = false) => (
    <div className={`py-2 ${isMissing ? 'bg-yellow-50 -mx-2 px-2 rounded' : ''}`}>
      <dt className="text-sm font-medium text-gray-500 flex items-center gap-1">
        {label}
        {isMissing && (
          <AlertCircle className="h-3 w-3 text-yellow-500" />
        )}
      </dt>
      <dd className={`mt-1 text-sm ${value ? 'text-gray-900' : 'text-gray-400 italic'}`}>
        {value || 'Not provided'}
      </dd>
    </div>
  );

  const isFieldMissing = (fieldName: string) => 
    missingFields.some(f => f.toLowerCase().includes(fieldName.toLowerCase()));

  return (
    <div className="space-y-6">
      {/* Missing Fields Alert */}
      {missingFields.length > 0 && (
        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
          <div className="flex items-start gap-3">
            <AlertCircle className="h-5 w-5 text-yellow-600 mt-0.5" />
            <div>
              <h4 className="font-medium text-yellow-800">Missing Required Fields</h4>
              <ul className="mt-1 text-sm text-yellow-700 list-disc list-inside">
                {missingFields.map((field, index) => (
                  <li key={index}>{field}</li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}

      {/* Policy Information */}
      <div className="bg-white rounded-lg border p-4">
        <div className="flex items-center gap-2 mb-3 pb-2 border-b">
          <FileText className="h-5 w-5 text-blue-600" />
          <h3 className="font-semibold text-gray-800">Policy Information</h3>
        </div>
        <dl className="grid grid-cols-2 gap-x-4">
          {renderField('Policy Number', data.policyInfo.policyNumber, isFieldMissing('Policy Number'))}
          {renderField('Policyholder Name', data.policyInfo.policyholderName, isFieldMissing('Policyholder'))}
          {renderField('Effective Start', data.policyInfo.effectiveDateStart)}
          {renderField('Effective End', data.policyInfo.effectiveDateEnd)}
        </dl>
      </div>

      {/* Incident Information */}
      <div className="bg-white rounded-lg border p-4">
        <div className="flex items-center gap-2 mb-3 pb-2 border-b">
          <Calendar className="h-5 w-5 text-orange-600" />
          <h3 className="font-semibold text-gray-800">Incident Information</h3>
        </div>
        <dl className="grid grid-cols-2 gap-x-4">
          {renderField('Date', data.incidentInfo.date, isFieldMissing('Incident Date'))}
          {renderField('Time', data.incidentInfo.time)}
          {renderField('Location', data.incidentInfo.location, isFieldMissing('Location'))}
        </dl>
        <div className="mt-2">
          {renderField('Description', data.incidentInfo.description, isFieldMissing('Description'))}
        </div>
      </div>

      {/* Asset Details */}
      <div className="bg-white rounded-lg border p-4">
        <div className="flex items-center gap-2 mb-3 pb-2 border-b">
          <Car className="h-5 w-5 text-purple-600" />
          <h3 className="font-semibold text-gray-800">Asset Details</h3>
        </div>
        <dl className="grid grid-cols-2 gap-x-4">
          {renderField('Asset Type', data.assetDetails.assetType, isFieldMissing('Asset Type'))}
          {renderField('Asset ID (VIN)', data.assetDetails.assetId)}
          {renderField('Make', data.assetDetails.make)}
          {renderField('Model', data.assetDetails.model)}
          {renderField('Year', data.assetDetails.year)}
          {renderField('Estimated Damage', formatCurrency(data.assetDetails.estimatedDamage), isFieldMissing('Estimated Damage'))}
        </dl>
        {data.assetDetails.damageDescription && (
          <div className="mt-2">
            {renderField('Damage Description', data.assetDetails.damageDescription)}
          </div>
        )}
      </div>

      {/* Involved Parties */}
      <div className="bg-white rounded-lg border p-4">
        <div className="flex items-center gap-2 mb-3 pb-2 border-b">
          <User className="h-5 w-5 text-green-600" />
          <h3 className="font-semibold text-gray-800">Involved Parties</h3>
        </div>
        {data.involvedParties.length === 0 ? (
          <p className="text-gray-500 italic text-sm">No parties extracted</p>
        ) : (
          <div className="space-y-4">
            {data.involvedParties.map((party, index) => (
              <div key={index} className="p-3 bg-gray-50 rounded-lg">
                <div className="flex items-center justify-between mb-2">
                  <span className="font-medium text-gray-800">{party.name || 'Unknown'}</span>
                  <span className="text-xs px-2 py-1 rounded-full bg-gray-200 text-gray-600 capitalize">
                    {party.role.replace('_', ' ')}
                  </span>
                </div>
                <div className="grid grid-cols-2 gap-2 text-sm">
                  {party.contactPhone && (
                    <div className="flex items-center gap-1 text-gray-600">
                      <Phone className="h-3 w-3" />
                      {party.contactPhone}
                    </div>
                  )}
                  {party.contactEmail && (
                    <div className="flex items-center gap-1 text-gray-600">
                      <Mail className="h-3 w-3" />
                      {party.contactEmail}
                    </div>
                  )}
                  {party.address && (
                    <div className="flex items-center gap-1 text-gray-600 col-span-2">
                      <MapPin className="h-3 w-3" />
                      {party.address}
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Additional Info */}
      <div className="bg-white rounded-lg border p-4">
        <div className="flex items-center gap-2 mb-3 pb-2 border-b">
          <DollarSign className="h-5 w-5 text-teal-600" />
          <h3 className="font-semibold text-gray-800">Claim Summary</h3>
        </div>
        <dl className="grid grid-cols-2 gap-x-4">
          {renderField('Claim Type', data.claimType, isFieldMissing('Claim Type'))}
          {renderField('Initial Estimate', formatCurrency(data.initialEstimate))}
        </dl>
        {data.attachments.length > 0 && (
          <div className="mt-3">
            <dt className="text-sm font-medium text-gray-500">Attachments</dt>
            <dd className="mt-1 flex flex-wrap gap-2">
              {data.attachments.map((attachment, index) => (
                <span
                  key={index}
                  className="inline-flex items-center px-2 py-1 rounded text-xs bg-gray-100 text-gray-700"
                >
                  <FileText className="h-3 w-3 mr-1" />
                  {attachment}
                </span>
              ))}
            </dd>
          </div>
        )}
      </div>
    </div>
  );
}
