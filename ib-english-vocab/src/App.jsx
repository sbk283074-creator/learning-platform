import { useState } from 'react'

const words = [
    'abate', 'absolve', 'access', 'accrue', 'accredit', 'accord', 'accountable',
    'acute', 'acquiesce', 'adapt', 'adequate', 'adhere', 'adjacent', 'adjust',
    'administer', 'adolescent', 'adopt', 'aerate', 'affect'
]

function App() {
  return (
    <div className="App">
      <h1>IB English Vocabulary</h1>
      <ol>
        {words.map((word, index) => (
          <li key={index}>{word}</li>
        ))}
      </ol>
    </div>
  )
}

export default App