import { useState, useEffect } from 'react'
import api from '../services/api'

function Agendamentos() {
  const [agendamentos, setAgendamentos] = useState([])
  const [carregando, setCarregando] = useState(true)

  async function carregarAgendamentos() {
    setCarregando(true)
    try {
      const resposta = await api.get('/agendamento/')
      setAgendamentos(resposta.data)
    } catch (erro) {
      console.error(erro)
    } finally {
      setCarregando(false)
    }
  }

  useEffect(() => {
    // veja o comentario equivalente em Conteudos.jsx - evita a chamada
    // duplicada causada pelo React.StrictMode em desenvolvimento
    let ativo = true
    const timer = setTimeout(() => {
      if (ativo) carregarAgendamentos()
    }, 0)
    return () => {
      ativo = false
      clearTimeout(timer)
    }
  }, [])

  function formatarData(dataIso) {
    const [ano, mes, dia] = dataIso.split('-')
    return `${dia}/${mes}/${ano}`
  }

  return (
    <div className="p-6 max-w-4xl mx-auto">
      <h1 className="text-2xl font-bold text-slate-800 mb-2">Agendamentos</h1>
      <p className="text-xs text-slate-400 mb-6">
        Tela extra de visualização — não fazia parte do CRUD exigido, criada
        para acompanhar os agendamentos gerados pelo agente de IA.
      </p>

      {carregando && <p className="text-slate-400 text-sm">Carregando...</p>}

      {!carregando && agendamentos.length === 0 && (
        <p className="text-slate-400 text-sm">Nenhum agendamento ainda.</p>
      )}

      <div className="space-y-3">
        {agendamentos.map((ag) => (
          <div
            key={ag.id}
            className="bg-white border border-slate-200 rounded-xl p-4 flex justify-between items-center"
          >
            <div>
              <h3 className="font-semibold text-slate-800">{ag.nome_paciente}</h3>
              <p className="text-xs text-slate-400">{ag.telefone_paciente}</p>
              <p className="text-sm text-slate-600 mt-1">
                {formatarData(ag.data_consulta)} às {ag.horario} · conversa #{ag.conversa_id}
              </p>
            </div>
            <span
              className={`text-xs font-semibold px-3 py-1 rounded-full ${
                ag.status === 'confirmado'
                  ? 'bg-green-100 text-green-700'
                  : 'bg-red-100 text-red-700'
              }`}
            >
              {ag.status}
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}

export default Agendamentos