-- Monta em tempo de jogo a malha compacta de roblox/converter.mjs. Precisa de "Allow Mesh / Image APIs" ligado em Experience Settings > Security.
-- Malha.montar(texto) devolve um MeshPart com a geometria centrada na peça e o centro, em studs, a partir do pé da planta.
local asset, encoding = game:GetService("AssetService"), game:GetService("EncodingService")
local V = Vector3.new
local MAGIC, PASSO = 0x334d4600, 15 -- xyz i16, rgb u8, uv u16, normal octaédrica u8×2
local Malha = {}

local function normalDe(a, b)
	local x, z = a / 127.5 - 1, b / 127.5 - 1
	local y = 1 - math.abs(x) - math.abs(z)
	if y < 0 then
		x, z = (1 - math.abs(z)) * (if x < 0 then -1 else 1), (1 - math.abs(x)) * (if z < 0 then -1 else 1)
	end
	return V(x, y, z).Unit
end

function Malha.montar(texto)
	local d = encoding:DecompressBuffer(encoding:Base64Decode(buffer.fromstring(texto)), Enum.CompressionAlgorithm.Zstd)
	assert(buffer.readu32(d, 0) == MAGIC, "Formato de malha inesperado")
	local n, t = buffer.readu32(d, 4), buffer.readu32(d, 8)
	local em = assert(asset:CreateEditableMesh(), "Memória de malha indisponível")
	local A = Enum.MeshAttribute
	-- Cores, normais e posições repetidas dividem o mesmo id. O GLB repete vértices nas costuras de textura.
	local function tabela() return { valores = {}, porChave = {}, porVertice = table.create(n) } end
	local cores, uvs, normais, pontos = tabela(), tabela(), tabela(), tabela()
	local menor, maior = V(1, 1, 1) * 1e6, V(1, 1, 1) * -1e6
	local function guardar(tb, i, chave, valor)
		local k = tb.porChave[chave]
		if not k then
			table.insert(tb.valores, valor)
			k = #tb.valores
			tb.porChave[chave] = k
		end
		tb.porVertice[i] = k
	end
	for i = 1, n do
		local k = 12 + PASSO * (i - 1)
		local p = V(buffer.readi16(d, k), buffer.readi16(d, k + 2), buffer.readi16(d, k + 4)) * 0.0013
		menor, maior = menor:Min(p), maior:Max(p)
		guardar(pontos, i, p, p)
		local r, g, b = buffer.readu8(d, k + 6), buffer.readu8(d, k + 7), buffer.readu8(d, k + 8)
		guardar(cores, i, r * 65536 + g * 256 + b, Color3.fromRGB(r, g, b))
		local u, v = buffer.readu16(d, k + 9), buffer.readu16(d, k + 11)
		guardar(uvs, i, u + v * 65536, Vector2.new(u / 65535, v / 65535))
		local o = buffer.readu16(d, k + 13)
		guardar(normais, i, o, normalDe(o % 256, o // 256))
		if i % 1024 == 0 then task.wait() end
	end
	local centro = (menor + maior) / 2
	for i, p in pontos.valores do pontos.valores[i] = p - centro end
	local ids = em:BatchAdd(A.Vertex, pontos.valores)
	local tri, cantos = {}, {}
	for i = 1, t do
		local k = 12 + PASSO * n + 7 * (i - 1)
		local a, b, c = buffer.readu16(d, k) + 1, buffer.readu16(d, k + 2) + 1, buffer.readu16(d, k + 4) + 1
		local va, vb, vc = ids[pontos.porVertice[a]], ids[pontos.porVertice[b]], ids[pontos.porVertice[c]]
		if va ~= vb and vb ~= vc and vc ~= va then
			table.insert(tri, { a, b, c })
			table.insert(cantos, { va, vb, vc })
		end
	end
	local faces = em:BatchAdd(A.Face, cantos)
	for atributo, tb in { [A.Color] = cores, [A.UV] = uvs, [A.Normal] = normais } do
		local novos = if atributo == A.Color then em:BatchAdd(atributo, tb.valores, table.create(#tb.valores, 1)) else em:BatchAdd(atributo, tb.valores)
		local porFace = table.create(#tri)
		for i, f in tri do
			porFace[i] = { novos[tb.porVertice[f[1]]], novos[tb.porVertice[f[2]]], novos[tb.porVertice[f[3]]] }
		end
		em:BatchSetFaceAttributes(faces, porFace)
	end
	-- A cópia de tamanho fixo gasta menos memória que a editável.
	local ok, fixo = pcall(asset.CreateEditableMeshAsync, asset, Content.fromObject(em), { FixedSize = true })
	if ok and fixo then em:Destroy() else fixo = em end
	local parte = asset:CreateMeshPartAsync(Content.fromObject(fixo), { CollisionFidelity = Enum.CollisionFidelity.Box })
	parte.Anchored, parte.CanCollide, parte.CanTouch, parte.CanQuery = true, false, false, false
	parte.DoubleSided = true
	return parte, centro
end
return Malha
