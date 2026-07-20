import { useState, useEffect } from 'react'
import api from '../services/api'

function Conteudos() {
  const [conteudos, setConteudos] = useState([])
  const [carregando, setCarregando] = useState(true)
  const [editandoId, setEditandoId] = useState(null)
  const [form, setForm] = useState({ titulo: '', descricao: '', texto: '' })
  const [salvando, setSalvando] = useState(false)

  async function carregarConteudos() {
    setCarregando(true)
    try {
      const resposta = await api.get('/conteudo/')
      setConteudos(resposta.data)
    } catch (erro) {
      console.error(erro)
    } finally {
      setCarregando(false)
    }
  }

  useEffect(() => {
    // agenda a chamada em vez de rodar direto - isso evita a chamada
    // duplicada que o React.StrictMode causa em desenvolvimento (ele monta,
    // desmonta e monta o componente de novo de forma sincrona; o cleanup
    // abaixo cancela a chamada agendada na primeira montagem, sobrando so
    // uma chamada real, da segunda montagem)
    let ativo = true
    const timer = setTimeout(() => {
      if (ativo) carregarConteudos()
    }, 0)
    return () => {
      ativo = false
      clearTimeout(timer)
    }
  }, [])

  function iniciarEdicao(conteudo) {
    setEditandoId(conteudo.id)
    setForm({
      titulo: conteudo.titulo,
      descricao: conteudo.descricao || '',
      texto: conteudo.texto,
    })
  }

  function cancelarEdicao() {
    setEditandoId(null)
    setForm({ titulo: '', descricao: '', texto: '' })
  }

  async function salvar() {
    if (!form.titulo.trim() || !form.texto.trim()) {
      alert('Título e texto são obrigatórios.')
      return
    }

    setSalvando(true)
    try {
      if (editandoId) {
        await api.put(`/conteudo/${editandoId}`, form)
      } else {
        await api.post('/conteudo/', form)
      }
      cancelarEdicao()
      await carregarConteudos()
    } catch (erro) {
      alert('Não foi possível salvar. Tente novamente.')
      console.error(erro)
    } finally {
      setSalvando(false)
    }
  }

  async function excluir(id) {
    const confirmar = window.confirm('Tem certeza que deseja excluir este conteúdo?')
    if (!confirmar) return

    try {
      await api.delete(`/conteudo/${id}`)
      await carregarConteudos()
    } catch (erro) {
      alert('Não foi possível excluir. Tente novamente.')
      console.error(erro)
    }
  }

  return (
    <div className="p-6 max-w-4xl mx-auto">
      <h1 className="text-2xl font-bold text-slate-800 mb-6">
        Base de Conhecimento
      </h1>

      <div className="bg-white border border-slate-200 rounded-xl p-5 mb-8">
        <h2 className="font-semibold text-slate-700 mb-4">
          {editandoId ? 'Editar conteúdo' : 'Novo conteúdo'}
        </h2>

        <div className="space-y-3">
          <input
            type="text"
            placeholder="Título"
            value={form.titulo}
            onChange={(e) => setForm({ ...form, titulo: e.target.value })}
            className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          <input
            type="text"
            placeholder="Descrição (opcional)"
            value={form.descricao}
            onChange={(e) => setForm({ ...form, descricao: e.target.value })}
            className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          <textarea
            placeholder="Texto"
            rows={4}
            value={form.texto}
            onChange={(e) => setForm({ ...form, texto: e.target.value })}
            className="w-full border border-slate-300 rounded-lg px-3 py-2 text-sm resize-none focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        <div className="flex gap-3 mt-4">
          <button
            onClick={salvar}
            disabled={salvando}
            className="bg-blue-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-blue-700 disabled:opacity-40 transition-colors"
          >
            {editandoId ? 'Salvar alteração' : 'Cadastrar'}
          </button>
          {editandoId && (
            <button
              onClick={cancelarEdicao}
              className="bg-slate-100 text-slate-600 px-4 py-2 rounded-lg text-sm font-medium hover:bg-slate-200 transition-colors"
            >
              Cancelar
            </button>
          )}
        </div>
      </div>

      <h2 className="font-semibold text-slate-700 mb-3">Conteúdos cadastrados</h2>

      {carregando && <p className="text-slate-400 text-sm">Carregando...</p>}

      {!carregando && conteudos.length === 0 && (
        <p className="text-slate-400 text-sm">Nenhum conteúdo cadastrado ainda.</p>
      )}

      <div className="space-y-3">
        {conteudos.map((conteudo) => (
          <div
            key={conteudo.id}
            className="bg-white border border-slate-200 rounded-xl p-4 flex justify-between items-start"
          >
            <div>
              <h3 className="font-semibold text-slate-800">{conteudo.titulo}</h3>
              {conteudo.descricao && (
                <p className="text-xs text-slate-400 mb-1">{conteudo.descricao}</p>
              )}
              <p className="text-sm text-slate-600">{conteudo.texto}</p>
            </div>
            <div className="flex gap-2 shrink-0 ml-4">
              <button
                onClick={() => iniciarEdicao(conteudo)}
                className="text-blue-600 text-sm font-medium hover:underline"
              >
                Editar
              </button>
              <button
                onClick={() => excluir(conteudo.id)}
                className="text-red-500 text-sm font-medium hover:underline"
              >
                Excluir
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

export default Conteudos