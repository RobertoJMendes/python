import { useState, useEffect } from 'react'
import { Pencil, Trash2, CheckCircle2, XCircle } from 'lucide-react'
import { GlowButton } from './GlowButton'
import './App.css'

const API_URL = 'http://localhost:8080/condutores'

function App() {
  const [condutores, setCondutores] = useState([])
  const [editandoId, setEditandoId] = useState(null)
  const [erro, setErro] = useState('')

  // Estado inicial do formulário baseado no schema CondutorCreate
  const [form, setForm] = useState({
    nome: '',
    cpf: '',
    cnh: '',
    categoria_cnh: '',
    ativo: true
  })

  // Busca todos os condutores da API (GET /condutores/)
  const carregarCondutores = async () => {
    try {
      const resposta = await fetch(`${API_URL}/`)
      const dados = await resposta.json()
      setCondutores(dados)
    } catch {
      setErro(
        'Não foi possível conectar à API. Verifique se o FastAPI está rodando.'
      )
    }
  }

  useEffect(() => {
    carregarCondutores()
  }, [])

  // Envia o formulário para Cadastrar (POST) ou Atualizar (PUT)
  const handleSubmit = async (e) => {
    e.preventDefault()
    setErro('')

    try {
      let resposta

      if (editandoId) {
        // UPDATE (PUT): Envia apenas os campos permitidos pelo CondutorUpdate
        resposta = await fetch(`${API_URL}/${editandoId}`, {
          method: 'PUT',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            nome: form.nome,
            categoria_cnh: form.categoria_cnh,
            ativo: form.ativo
          })
        })
      } else {
        // CREATE (POST): Envia todos os campos do CondutorCreate
        resposta = await fetch(`${API_URL}/`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(form)
        })
      }

      if (!resposta.ok) {
        const erroApi = await resposta.json()
        throw new Error(erroApi.detail || 'Erro ao salvar condutor.')
      }

      limparFormulario()
      carregarCondutores()
    } catch (err) {
      setErro(err.message)
    }
  }

  // Preenche o formulário para edição
  const iniciarEdicao = (condutor) => {
    setEditandoId(condutor.id)
    setErro('')
    setForm({
      nome: condutor.nome,
      cpf: condutor.cpf,
      cnh: condutor.cnh,
      categoria_cnh: condutor.categoria_cnh,
      ativo: condutor.ativo
    })
  }

  // Exclui um condutor (DELETE /condutores/{id})
  const deletarCondutor = async (id) => {
    if (!window.confirm('Tem certeza que deseja excluir este condutor?')) return

    try {
      const resposta = await fetch(`${API_URL}/${id}`, { method: 'DELETE' })
      if (resposta.ok) {
        carregarCondutores()
      }
    } catch {
      setErro('Erro ao excluir condutor.')
    }
  }

  const limparFormulario = () => {
    setEditandoId(null)
    setForm({ nome: '', cpf: '', cnh: '', categoria_cnh: '', ativo: true })
  }

  return (
    <div
      style={{
        maxWidth: '700px',
        margin: '0 auto',
        padding: '20px',
        fontFamily: 'sans-serif'
      }}
    >
      <h1>CRUD de Condutores</h1>

      {erro && (
        <div
          style={{
            background: '#ffdddd',
            color: '#a00',
            padding: '10px',
            marginBottom: '15px',
            borderRadius: '4px'
          }}
        >
          {erro}
        </div>
      )}

      {/* Formulário de Cadastro / Edição */}
      <form
        onSubmit={handleSubmit}
        style={{
          display: 'flex',
          flexDirection: 'column',
          gap: '10px',
          marginBottom: '30px'
        }}
      >
        <h3>{editandoId ? 'Editando Condutor' : 'Novo Condutor'}</h3>

        <input
          type="text"
          placeholder="Nome completo (mín. 3 letras)"
          value={form.nome}
          onChange={(e) => setForm({ ...form, nome: e.target.value })}
          className="inputStyle"
          required
        />

        <input
          type="text"
          placeholder="CPF (ex: 123.456.789-00)"
          value={form.cpf}
          onChange={(e) => setForm({ ...form, cpf: e.target.value })}
          disabled={!!editandoId}
          className="inputStyle"
          required
        />

        <input
          type="text"
          placeholder="CNH (9 a 11 dígitos)"
          value={form.cnh}
          onChange={(e) => setForm({ ...form, cnh: e.target.value })}
          disabled={!!editandoId}
          className="inputStyle"
          required
        />

        <input
          type="text"
          placeholder="Categoria CNH (ex: AB)"
          value={form.categoria_cnh}
          onChange={(e) => setForm({ ...form, categoria_cnh: e.target.value })}
          className="inputStyle"
          required
        />

        <label style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <input
            type="checkbox"
            checked={form.ativo}
            onChange={(e) => setForm({ ...form, ativo: e.target.checked })}
          />
          Condutor Ativo
        </label>

        <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
          <GlowButton type="submit">
            {editandoId ? 'Salvar Alterações' : 'Cadastrar'}
          </GlowButton>

          {editandoId && (
            <button type="button" onClick={limparFormulario}>
              Cancelar
            </button>
          )}
        </div>
      </form>

      {/* Lista de Condutores (Nome + Ícones em cima, demais dados embaixo) */}
      <h3>Condutores Cadastrados</h3>
      <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
        {condutores.map((c) => (
          <div
            key={c.id}
            style={{
              border: '1px solid #ccc',
              borderRadius: '8px',
              padding: '14px 16px',
              display: 'flex',
              flexDirection: 'column',
              gap: '8px'
            }}
          >
            {/* LINHA DE CIMA: Nome + Ícones com Tooltip customizado */}
            <div
              style={{
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center',
                gap: '10px'
              }}
            >
              <strong style={{ fontSize: '1.1rem' }}>{c.nome}</strong>

              <div
                style={{ display: 'flex', alignItems: 'center', gap: '12px' }}
              >
                {c.ativo ? (
                  <span
                    className="tooltip"
                    data-tooltip="Ativo"
                    style={{ color: '#16a34a' }}
                  >
                    <CheckCircle2 size={18} aria-label="Ativo" />
                  </span>
                ) : (
                  <span
                    className="tooltip"
                    data-tooltip="Inativo"
                    style={{ color: '#dc2626' }}
                  >
                    <XCircle size={18} aria-label="Inativo" />
                  </span>
                )}

                <button
                  onClick={() => iniciarEdicao(c)}
                  className="tooltip"
                  data-tooltip="Editar"
                  aria-label="Editar"
                  style={{
                    cursor: 'pointer',
                    background: 'none',
                    border: 'none',
                    padding: 0,
                    color: '#2563eb'
                  }}
                >
                  <Pencil size={18} />
                </button>

                <button
                  onClick={() => deletarCondutor(c.id)}
                  className="tooltip"
                  data-tooltip="Excluir"
                  aria-label="Excluir"
                  style={{
                    cursor: 'pointer',
                    background: 'none',
                    border: 'none',
                    padding: 0,
                    color: '#dc2626'
                  }}
                >
                  <Trash2 size={18} />
                </button>
              </div>
            </div>

            {/* LINHA DE BAIXO: CPF, CNH e Categoria */}
            <div style={{ fontSize: '0.92rem', color: '#555' }}>
              <span>
                <strong>CPF:</strong> {c.cpf}
              </span>{' '}
              &nbsp;|&nbsp;
              <span>
                <strong>CNH:</strong> {c.cnh}
              </span>{' '}
              &nbsp;|&nbsp;
              <span>
                <strong>Cat.:</strong> {c.categoria_cnh}
              </span>
            </div>
          </div>
        ))}

        {condutores.length === 0 && (
          <p style={{ textAlign: 'center', color: '#666' }}>
            Nenhum condutor cadastrado.
          </p>
        )}
      </div>
    </div>
  )
}

export default App
