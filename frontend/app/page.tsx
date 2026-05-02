'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'

export default function Home() {
  const router = useRouter()
  const [isAnalyzing, setIsAnalyzing] = useState(false)

  return (
    <main className="min-h-screen bg-gradient-to-b from-blue-50 to-white">
      <div className="container mx-auto px-4 py-16">
        {/* Header */}
        <div className="text-center mb-16">
          <h1 className="text-6xl font-bold text-gray-900 mb-4">
            Deep<span className="text-blue-600">Brix</span>
          </h1>
          <p className="text-xl text-gray-600 mb-2">
            Chess Cognitive Bias Detector
          </p>
          <p className="text-gray-500">
            Analyze your chess games to identify cognitive biases and improve your decision-making
          </p>
        </div>

        {/* Features */}
        <div className="grid md:grid-cols-3 gap-8 mb-16">
          <div className="bg-white p-6 rounded-lg shadow-md">
            <div className="text-4xl mb-4">♟️</div>
            <h3 className="text-xl font-semibold mb-2">Chess Analysis</h3>
            <p className="text-gray-600">
              Powered by Stockfish engine to detect blunders and mistakes in your games
            </p>
          </div>
          
          <div className="bg-white p-6 rounded-lg shadow-md">
            <div className="text-4xl mb-4">🧠</div>
            <h3 className="text-xl font-semibold mb-2">Bias Detection</h3>
            <p className="text-gray-600">
              AI-powered analysis identifies 8 cognitive biases affecting your play
            </p>
          </div>
          
          <div className="bg-white p-6 rounded-lg shadow-md">
            <div className="text-4xl mb-4">📊</div>
            <h3 className="text-xl font-semibold mb-2">Personalized Insights</h3>
            <p className="text-gray-600">
              Get targeted exercises and strategies to improve your decision-making
            </p>
          </div>
        </div>

        {/* CTA */}
        <div className="text-center">
          <div className="bg-white p-8 rounded-lg shadow-lg max-w-2xl mx-auto">
            <h2 className="text-3xl font-bold mb-4">Ready to Analyze Your Game?</h2>
            <p className="text-gray-600 mb-6">
              Upload a PGN file or paste your game to get started
            </p>
            
            <div className="space-y-4">
              <button
                onClick={() => router.push('/analyze')}
                className="w-full bg-blue-600 text-white px-8 py-4 rounded-lg font-semibold hover:bg-blue-700 transition-colors"
              >
                Upload PGN File
              </button>
              
              <button
                onClick={() => router.push('/analyze')}
                className="w-full bg-gray-100 text-gray-700 px-8 py-4 rounded-lg font-semibold hover:bg-gray-200 transition-colors"
              >
                Paste PGN Text
              </button>
            </div>
          </div>
        </div>

        {/* 8 Biases */}
        <div className="mt-16">
          <h2 className="text-3xl font-bold text-center mb-8">8 Cognitive Biases We Detect</h2>
          <div className="grid md:grid-cols-4 gap-4">
            {[
              { name: 'Sunk Cost Fallacy', icon: '💸' },
              { name: 'Tunnel Vision', icon: '🔭' },
              { name: 'Overconfidence', icon: '😎' },
              { name: 'Confirmation Bias', icon: '✅' },
              { name: 'Availability Heuristic', icon: '⚡' },
              { name: 'Loss Aversion', icon: '😰' },
              { name: 'Anchoring Bias', icon: '⚓' },
              { name: 'Salience Bias', icon: '✨' },
            ].map((bias) => (
              <div key={bias.name} className="bg-white p-4 rounded-lg shadow text-center">
                <div className="text-3xl mb-2">{bias.icon}</div>
                <p className="text-sm font-medium text-gray-700">{bias.name}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Footer */}
        <div className="mt-16 text-center text-gray-500 text-sm">
          <p>Powered by Stockfish, Groq Llama 3.1, and IBM watsonx.ai</p>
          <p className="mt-2">
            <a href="/docs" className="text-blue-600 hover:underline">API Documentation</a>
            {' • '}
            <a href="https://github.com" className="text-blue-600 hover:underline">GitHub</a>
          </p>
        </div>
      </div>
    </main>
  )
}

// Made with Bob
