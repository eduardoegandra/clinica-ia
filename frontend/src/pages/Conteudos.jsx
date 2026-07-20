import { useState, useEffect } from 'react'
import api from '../services/api'
import ConfirmModal from '../components/ConfirmModal'

const LIMITE_CARACTERES_LISTAGEM = 150

function truncar(texto, limite = LIMITE_CARACTERES_LISTAGEM) {
  if (!texto || texto.length <= limite) return texto
  return texto.slice(0, limite).trimEnd() + '...'
}

function Conteudos() {
  const [conteudos, setConteudos] = useState([])
  const [carregando, setCarregando] = useState(true)
  const [editandoId, setEditandoId] = useState(null)
  const [form, setForm] = useState({ titulo: '', descricao: '', texto: '' })
  const [salvando, setSalvando] = useState(false)
  const [modalAberto, setModalAberto] = useState(false)
  const [idParaExcluir, setIdParaExcluir] = useState(null)
  const [expandidos, setExpandidos] = useState(new Set())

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
    let ativo = true
    const timer = setTimeout(() => {
      if (ativo) carregarConteudos()
    }, 0)
    return () => {
      ativo = false
      clearTimeout(timer)
    }
  }, [])

  function alternarExpandido(id) {
    setExpandidos((atual) => {
      const novo = new Set(atual)
      if (novo.has(id)) {
        novo.delete(id)
      } else {
        novo.add(id)
      }
      return novo
    })
  }

  function abrirModalNovo() {
    setEditandoId(null)
    setForm({ titulo: '', descricao: '', texto: '' })
    setModalAberto(true)
  }

  function abrirModalEdicao(conteudo) {
    setEditandoId(conteudo.id)
    setForm({
      titulo: conteudo.titulo,
      descricao: conteudo.descricao || '',
      texto: conteudo.texto,
    })
    setModalAberto(true)
  }

  function fecharModal() {
    setModalAberto(false)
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
      fecharModal()
      await carregarConteudos()
    } catch (erro) {
      alert('Não foi possível salvar. Tente novamente.')
      console.error(erro)
    } finally {
      setSalvando(false)
    }
  }

  function pedirConfirmacaoExclusao(id) {
    setIdParaExcluir(id)
  }

  async function confirmarExclusao() {
    try {
      await api.delete(`/conteudo/${idParaExcluir}`)
      await carregarConteudos()
    } catch (erro) {
      alert('Não foi possível excluir. Tente novamente.')
      console.error(erro)
    } finally {
      setIdParaExcluir(null)
    }
  }

  return (
    <div className="p-6 max-w-4xl mx-auto">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold text-slate-800">Base de Conhecimento</h1>
        <button
          onClick={abrirModalNovo}
          className="bg-blue-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-blue-700 transition-colors"
        >
          + Novo conteúdo
        </button>
      </div>

      {carregando && <p className="text-slate-400 text-sm">Carregando...</p>}

      {!carregando && conteudos.length === 0 && (
        <p className="text-slate-400 text-sm">Nenhum conteúdo cadastrado ainda.</p>
      )}

      <div className="space-y-3">
        {conteudos.map((conteudo) => {
          const precisaTruncar = conteudo.texto && conteudo.texto.length > LIMITE_CARACTERES_LISTAGEM
          const estaExpandido = expandidos.has(conteudo.id)
          const textoExibido = estaExpandido || !precisaTruncar
            ? conteudo.texto
            : truncar(conteudo.texto)

          return (
            <div
              key={conteudo.id}
              className="bg-white border border-slate-200 rounded-xl p-4 flex justify-between items-start"
            >
              <div>
                <h3 className="font-semibold text-slate-800">{conteudo.titulo}</h3>
                {conteudo.descricao && (
                  <p className="text-xs text-slate-400 mb-1">
                    {truncar(conteudo.descricao, 80)}
                  </p>
                )}
                <p className="text-sm text-slate-600 whitespace-pre-wrap">{textoExibido}</p>
                {precisaTruncar && (
                  <button
                    onClick={() => alternarExpandido(conteudo.id)}
                    className="text-xs text-blue-600 font-medium hover:underline mt-1"
                  >
                    {estaExpandido ? 'Ver menos' : 'Ver mais'}
                  </button>
                )}
              </div>
              <div className="flex gap-2 shrink-0 ml-4">
                <button
                  onClick={() => abrirModalEdicao(conteudo)}
                  className="text-blue-600 text-sm font-medium hover:underline"
                >
                  Editar
                </button>
                <button
                  onClick={() => pedirConfirmacaoExclusao(conteudo.id)}
                  className="text-red-500 text-sm font-medium hover:underline"
                >
                  Excluir
                </button>
              </div>
            </div>
          )
        })}
      </div>

      {/* modal de cadastro/edicao */}
      {modalAberto && (
        <div
          className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50"
          onClick={fecharModal}
        >
          <div
            className="bg-white rounded-xl p-6 w-full max-w-lg shadow-xl"
            onClick={(e) => e.stopPropagation()}
          >
            <h2 className="font-semibold text-slate-700 mb-4 text-lg">
              {editandoId ? 'Editar conteúdo' : 'Novo conteúdo'}
            </h2>

            <div className="space-y-3">
              <input
                type="text"
                placeholder="Título"
                value={form.titulo}
                onChange={(e) => setForm({ ...form, titulo: e.target.value })}
                autoFocus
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

            <div className="flex gap-3 mt-5">
              <button
                onClick={salvar}
                disabled={salvando}
                className="bg-blue-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-blue-700 disabled:opacity-40 transition-colors"
              >
                {editandoId ? 'Salvar alteração' : 'Cadastrar'}
              </button>
              <button
                onClick={fecharModal}
                className="bg-slate-100 text-slate-600 px-4 py-2 rounded-lg text-sm font-medium hover:bg-slate-200 transition-colors"
              >
                Cancelar
              </button>
            </div>
          </div>
        </div>
      )}

      {/* modal de confirmacao de exclusao */}
      <ConfirmModal
        aberto={idParaExcluir !== null}
        titulo="Excluir conteúdo"
        mensagem="Tem certeza que deseja excluir este conteúdo? Essa ação não pode ser desfeita."
        onConfirmar={confirmarExclusao}
        onCancelar={() => setIdParaExcluir(null)}
      />
    </div>
  )
}

export default Conteudos