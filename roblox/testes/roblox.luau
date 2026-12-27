-- O mínimo da API do Roblox para rodar src/client fora do Studio. Usado por cliente.mjs.
local DADOS, JSON_, MODULOS, PRONTOS = {}, {}, {}, {}
local mt = {}
local function vetor(x, y, z) return setmetatable({ X = x, Y = y, Z = z }, mt) end
mt.__index = function(v, k)
	if k == "Magnitude" then return math.sqrt(v.X ^ 2 + v.Y ^ 2 + v.Z ^ 2) end
	if k == "Unit" then return v / v.Magnitude end
	if k == "Min" then return function(a, b) return vetor(math.min(a.X, b.X), math.min(a.Y, b.Y), math.min(a.Z, b.Z)) end end
	if k == "Max" then return function(a, b) return vetor(math.max(a.X, b.X), math.max(a.Y, b.Y), math.max(a.Z, b.Z)) end end
	error("Vector3." .. k)
end
mt.__add = function(a, b) return vetor(a.X + b.X, a.Y + b.Y, a.Z + b.Z) end
mt.__sub = function(a, b) return vetor(a.X - b.X, a.Y - b.Y, a.Z - b.Z) end
mt.__mul = function(a, b) return vetor(a.X * b, a.Y * b, a.Z * b) end
mt.__div = function(a, b) return vetor(a.X / b, a.Y / b, a.Z / b) end
local Vector3 = { new = vetor, one = vetor(1, 1, 1) }
local Vector2 = { new = function(x, y) return { X = x, Y = y } end, zero = { X = 0, Y = 0 } }
local Color3 = { new = function(r, g, b) return { r, g, b } end, fromRGB = function(r, g, b) return { r, g, b } end }
-- CFrame só com giro em Y, que é o que o código usa.
local cmt = {}
cmt.__mul = function(a, b)
	local c, s, p = math.cos(a.giro), math.sin(a.giro), b.Position
	return setmetatable({ giro = a.giro + b.giro, Position = a.Position + vetor(p.X * c + p.Z * s, p.Y, p.Z * c - p.X * s) }, cmt)
end
local CFrame = {
	new = function(x, y, z) return setmetatable({ giro = 0, Position = if y then vetor(x, y, z) else x }, cmt) end,
	Angles = function(x, y, z)
		assert(x == 0 and z == 0)
		return setmetatable({ giro = y, Position = vetor(0, 0, 0) }, cmt)
	end,
}
local Enum = setmetatable({}, { __index = function(_, a) return setmetatable({}, { __index = function(_, b) return a .. "." .. b end }) end })
local Content = { fromObject = function(o) return { Object = o } end }

local function peca(em)
	local a, z = vetor(1, 1, 1) * 1e6, vetor(1, 1, 1) * -1e6
	for _, v in em.V do a, z = a:Min(v), z:Max(v) end
	assert(((a + z) / 2).Magnitude < 0.01, "geometria fora do centro da peça")
	for _, f in em.F do assert(f.uv and f.normal, "face sem textura ou normal") end
	return { Size = z - a, faces = #em.F, Clone = function(p) return table.clone(p) end }
end
local function malha()
	local em = { V = {}, F = {}, valores = {}, tipo = {} }
	local function novo(tipo, valor)
		table.insert(em.valores, valor)
		em.tipo[#em.valores] = tipo
		return #em.valores
	end
	function em:AddNormal(n) return novo("Normal", n) end
	function em:AddUV(u) return novo("UV", u) end
	function em:AddVertex(p) table.insert(em.V, p) return #em.V end
	function em:GetVertices() local r = {} for i in em.V do r[i] = i end return r end
	function em:GetPosition(i) return em.V[i] end
	function em:SetPosition(i, p) em.V[i] = p end
	function em:AddTriangle(a, b, c) assert(em.V[a] and em.V[b] and em.V[c]) table.insert(em.F, {}) return #em.F end
	function em:SetFaceUVs(f, u) em.F[f].uv = u end
	function em:SetFaceNormals(f, n) em.F[f].normal = n end
	function em:BatchAdd(atributo, lista)
		local tipo, r = atributo:match("%.(.+)"), {}
		for i, x in lista do
			if tipo == "Vertex" then r[i] = em:AddVertex(x)
			elseif tipo == "Face" then r[i] = em:AddTriangle(x[1], x[2], x[3])
			else r[i] = novo(tipo, x) end
		end
		return r
	end
	function em:BatchSetFaceAttributes(faces, porFace)
		assert(#faces == #porFace)
		for i, f in faces do
			for _, id in porFace[i] do
				local tipo = em.tipo[id]
				em.F[f][if tipo == "UV" then "uv" elseif tipo == "Normal" then "normal" else "cor"] = id
			end
		end
	end
	function em:Destroy() end
	return em
end
local servicos_quadro
local servicos = {
	AssetService = {
		CreateEditableMesh = malha,
		CreateEditableMeshAsync = function(_, c) return c.Object end,
		CreateMeshPartAsync = function(_, c) return peca(c.Object) end,
		CreateEditableImage = function(_, o) return { Size = o.Size, WritePixelsBuffer = function(_, _, t, b) assert(buffer.len(b) == t.X * t.Y * 4) end } end,
		CreateSurfaceAppearanceAsync = function(_, m) assert(m.ColorMap.Object) return { Clone = function(p) return table.clone(p) end } end,
	},
	EncodingService = { Base64Decode = function(_, b) return b end, DecompressBuffer = function(_, b) return assert(DADOS[buffer.tostring(b)]) end },
	HttpService = { JSONDecode = function(_, t) return assert(JSON_[t]) end },
	RunService = { PreRender = { Connect = function(_, f) servicos_quadro = f end } },
}
local pasta = { WaitForChild = function(_, n) return { Value = n } end }
servicos.ReplicatedStorage = { WaitForChild = function(_, n) assert(n == "Flora") return pasta end }
local game = { GetService = function(_, n) return assert(servicos[n], n) end }
local workspace = { CurrentCamera = { CFrame = CFrame.new(0, 20, 90) } }
local task = { wait = function() end }
local SCRIPT = setmetatable({}, { __index = function(t, k) return if k == "Parent" then t else k end })
local function require(n)
	if not PRONTOS[n] then PRONTOS[n] = MODULOS[n](SCRIPT) end
	return PRONTOS[n]
end
local function CONFERIR(quantas)
	local Flora, Cartoes = PRONTOS.Flora, PRONTOS.Cartoes
	local n = 0
	for nome in DADOS do
		local d = JSON_.Catalogo[nome]
		if not d then continue end
		local p = Flora.nova(nome, CFrame.new(5, 0, 7), 2)
		assert((p.Size - vetor(d.tam[1], d.tam[2], d.tam[3]) * 2).Magnitude < 0.02, nome .. ": tamanho")
		assert((p.CFrame.Position - vetor(5 + d.centro[1] * 2, d.centro[2] * 2, 7 + d.centro[3] * 2)).Magnitude < 0.02, nome .. ": posição")
		assert(p.faces <= d.tri and p.faces > d.tri * 0.97, `{nome}: {p.faces} faces de {d.tri}`)
		n += 1
	end
	assert(n == quantas)
	-- O cartão tem de cobrir a altura da planta que representa e virar a frente (-Z) para a câmera.
	for i = 0, 7 do
		local r = i * math.pi / 4
		workspace.CurrentCamera.CFrame = CFrame.new(math.sin(r) * 200, 10, -60 + math.cos(r) * 200)
		servicos_quadro()
		local _, giro = Cartoes.vista(Cartoes.arvores.Babacu, 0, math.sin(r), math.cos(r))
		assert(math.abs(-math.sin(giro) - math.sin(r)) + math.abs(-math.cos(giro) - math.cos(r)) < 1e-6, "cartão de costas")
	end
	local especies = 0
	for especie, serie in Cartoes.arvores do
		especies += 1
		for _, v in serie.vistas do assert(v.tam.Y > 0.5 * serie.alto and v.tam.Y <= serie.alto + 0.01, especie .. ": altura do cartão") end
	end
	print(`{n} plantas montadas, {especies} árvores com cartão, demonstração sem erro`)
end
