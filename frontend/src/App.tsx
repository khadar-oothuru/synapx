import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { FileUpload, RoutingCard, ExtractedDataView } from './components';
import { processDocument } from './services/api';
import { ProcessingResponse } from './types';
import { FileText, RefreshCw, CheckCircle, AlertCircle } from 'lucide-react';

function App() {
  const [result, setResult] = useState<ProcessingResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const mutation = useMutation({
    mutationFn: processDocument,
    onSuccess: (data) => {
      setResult(data);
      setError(null);
    },
    onError: (err: Error) => {
      setError(err.message || 'Failed to process document');
      setResult(null);
    },
  });

  const handleFileSelect = (file: File) => {
    mutation.mutate(file);
  };

  const handleReset = () => {
    setResult(null);
    setError(null);
  };

  return (
    <div className="min-h-screen bg-gray-100">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <FileText className="h-8 w-8 text-blue-600" />
              <div>
                <h1 className="text-2xl font-bold text-gray-900">
                  Insurance Claims Processing Agent
                </h1>
                <p className="text-sm text-gray-500">
                  Autonomous FNOL document extraction and routing
                </p>
              </div>
            </div>
            {result && (
              <button
                onClick={handleReset}
                className="flex items-center gap-2 px-4 py-2 bg-gray-100 hover:bg-gray-200 rounded-lg text-gray-700 transition-colors"
              >
                <RefreshCw className="h-4 w-4" />
                Process New Document
              </button>
            )}
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
        {!result ? (
          /* Upload Section */
          <div className="max-w-2xl mx-auto">
            <div className="bg-white rounded-xl shadow-sm p-8">
              <h2 className="text-lg font-semibold text-gray-800 mb-4">
                Upload FNOL Document
              </h2>
              <p className="text-gray-600 mb-6">
                Upload a First Notice of Loss (FNOL) document in PDF or TXT format. 
                The system will automatically extract key fields, validate the data, 
                and recommend an appropriate processing route.
              </p>
              
              <FileUpload 
                onFileSelect={handleFileSelect} 
                isLoading={mutation.isPending} 
              />

              {/* Error Message */}
              {error && (
                <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg flex items-start gap-3">
                  <AlertCircle className="h-5 w-5 text-red-600 mt-0.5" />
                  <div>
                    <h4 className="font-medium text-red-800">Processing Error</h4>
                    <p className="text-sm text-red-700">{error}</p>
                  </div>
                </div>
              )}

              {/* Features */}
              <div className="mt-8 grid grid-cols-2 gap-4">
                <div className="p-4 bg-blue-50 rounded-lg">
                  <h4 className="font-medium text-blue-800">AI-Powered Extraction</h4>
                  <p className="text-sm text-blue-600 mt-1">
                    Uses advanced LLM to extract policy, incident, and asset details
                  </p>
                </div>
                <div className="p-4 bg-green-50 rounded-lg">
                  <h4 className="font-medium text-green-800">Smart Routing</h4>
                  <p className="text-sm text-green-600 mt-1">
                    Automatically routes claims based on business rules
                  </p>
                </div>
                <div className="p-4 bg-yellow-50 rounded-lg">
                  <h4 className="font-medium text-yellow-800">Fraud Detection</h4>
                  <p className="text-sm text-yellow-600 mt-1">
                    Flags suspicious claims for investigation
                  </p>
                </div>
                <div className="p-4 bg-purple-50 rounded-lg">
                  <h4 className="font-medium text-purple-800">Validation</h4>
                  <p className="text-sm text-purple-600 mt-1">
                    Identifies missing and inconsistent fields
                  </p>
                </div>
              </div>
            </div>
          </div>
        ) : (
          /* Results Section */
          <div className="space-y-6">
            {/* Success Banner */}
            <div className="bg-green-50 border border-green-200 rounded-lg p-4 flex items-center gap-3">
              <CheckCircle className="h-6 w-6 text-green-600" />
              <div>
                <h3 className="font-medium text-green-800">
                  Document Processed Successfully
                </h3>
                <p className="text-sm text-green-700">
                  Claim ID: <span className="font-mono font-bold">{result.claimId}</span>
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              {/* Routing Decision - Takes 1 column */}
              <div className="lg:col-span-1">
                <RoutingCard
                  route={result.recommendedRoute}
                  reasoning={result.reasoning}
                  flags={result.flags}
                  priority={result.priority}
                  completenessScore={result.completenessScore}
                />
              </div>

              {/* Extracted Data - Takes 2 columns */}
              <div className="lg:col-span-2">
                <ExtractedDataView
                  data={result.extractedFields}
                  missingFields={result.missingFields}
                />
              </div>
            </div>

            {/* JSON Output */}
            <div className="bg-white rounded-lg border p-4">
              <h3 className="font-semibold text-gray-800 mb-3 flex items-center gap-2">
                <FileText className="h-5 w-5 text-gray-600" />
                Raw API Response
              </h3>
              <pre className="bg-gray-900 text-gray-100 p-4 rounded-lg overflow-x-auto text-sm">
                {JSON.stringify(
                  {
                    extractedFields: result.extractedFields,
                    missingFields: result.missingFields,
                    recommendedRoute: result.recommendedRoute,
                    reasoning: result.reasoning,
                  },
                  null,
                  2
                )}
              </pre>
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="bg-white border-t mt-auto">
        <div className="max-w-7xl mx-auto px-4 py-4 sm:px-6 lg:px-8">
          <p className="text-center text-sm text-gray-500">
            Insurance Claims Processing Agent - Synapx Assessment
          </p>
        </div>
      </footer>
    </div>
  );
}

export default App;
