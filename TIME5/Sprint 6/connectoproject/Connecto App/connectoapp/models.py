from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class Curso(models.Model):
    nome = models.CharField(max_length=100)

    def __str__(self):
        return self.nome


class Usuario(models.Model):
    nome = models.CharField(max_length=100)
    email = models.EmailField()
    senha = models.CharField(max_length=100)
    periodo = models.IntegerField()
    curso = models.ForeignKey(Curso, on_delete=models.CASCADE)

    def __str__(self):
        return self.nome


class PerfilUsuario(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="perfil",
    )

    foto = models.ImageField(
        upload_to="fotos_perfil/",
        blank=True,
    )

    curso = models.ForeignKey(
        "Curso",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="perfis",
    )

    periodo = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    instituicao = models.CharField(
        max_length=150,
        blank=True,
        default="",
    )

    def __str__(self):
        return self.usuario.username


class Empresa(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="empresa",
        null=True,
        blank=True,
    )
    nome = models.CharField(max_length=100)
    email = models.EmailField()
    descricao = models.TextField(blank=True)

    def __str__(self):
        return self.nome

    @property
    def iniciais(self):
        partes = [parte for parte in self.nome.split() if parte]
        return "".join(parte[0] for parte in partes[:2]).upper() or "EM"


class Oportunidade(models.Model):
    MODALIDADES = [
        ("Presencial", _("Presencial")),
        ("Híbrido", _("Híbrido")),
        ("Remoto", _("Remoto")),
    ]

    titulo = models.CharField(max_length=120)
    descricao = models.TextField()
    instituicao = models.CharField(max_length=100, blank=True)
    prazo = models.DateField(null=True, blank=True)
    empresa = models.ForeignKey(
        Empresa,
        on_delete=models.CASCADE,
        related_name="oportunidades",
    )

    cidade = models.CharField(max_length=100, blank=True)
    local = models.CharField(max_length=150, blank=True)
    modalidade = models.CharField(
        max_length=20,
        choices=MODALIDADES,
        default="Presencial",
    )
    area = models.CharField(max_length=100, blank=True)
    bolsa = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    requisitos = models.TextField(blank=True, help_text=_("Um requisito por linha"))
    ativa = models.BooleanField(default=True)
    publicada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-publicada_em", "-id"]

    def __str__(self):
        return self.titulo

    @property
    def publicada(self):
        return _("Publicada recentemente")

    @property
    def sobre_empresa(self):
        return self.empresa.descricao

    @property
    def lista_requisitos(self):
        return [linha.strip() for linha in self.requisitos.splitlines() if linha.strip()]


class Candidatura(models.Model):

    STATUS_ENVIADA = "enviada"
    STATUS_ANALISE = "em_analise"
    STATUS_ENTREVISTA = "entrevista"
    STATUS_APROVADA = "aprovada"
    STATUS_NAO_SELECIONADA = "nao_selecionada"
    STATUS_RETIRADA = "retirada"

    STATUS_CHOICES = [
        (STATUS_ENVIADA, _("Enviada")),
        (STATUS_ANALISE, _("Em análise")),
        (STATUS_ENTREVISTA, _("Entrevista")),
        (STATUS_APROVADA, _("Aprovada")),
        (
            STATUS_NAO_SELECIONADA,
            _("Não selecionada"),
        ),
        (STATUS_RETIRADA, _("Retirada")),
    ]

    ORIGENS = [
        ("home", _("Home")),
        ("match", _("Match")),
        ("detalhe", _("Detalhe da vaga")),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="candidaturas_connecto",
    )

    oportunidade = models.ForeignKey(
        Oportunidade,
        on_delete=models.CASCADE,
        related_name="candidaturas",
    )

    data_candidatura = models.DateTimeField(
        auto_now_add=True
    )

    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default=STATUS_ENVIADA,
    )

    status_atualizado_em = models.DateTimeField(
        auto_now=True
    )

    origem = models.CharField(
        max_length=20,
        choices=ORIGENS,
        default="home",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "usuario",
                    "oportunidade",
                ],
                name="candidatura_usuario_oportunidade_unica",
            )
        ]

        ordering = [
            "-data_candidatura"
        ]

    @property
    def status_descricao(self):
        descricoes = {
            self.STATUS_ENVIADA: _(
                "Sua candidatura foi enviada com sucesso."
            ),
            self.STATUS_ANALISE: _(
                "A empresa está avaliando seu perfil."
            ),
            self.STATUS_ENTREVISTA: _(
                "Você avançou para a etapa de entrevista."
            ),
            self.STATUS_APROVADA: _(
                "Sua candidatura foi aprovada."
            ),
            self.STATUS_NAO_SELECIONADA: _(
                "O processo foi encerrado para esta candidatura."
            ),
            self.STATUS_RETIRADA: _(
                "Esta candidatura foi retirada."
            ),
        }

        return descricoes.get(
            self.status,
            ""
        )

    def __str__(self):
        return (
            f"{self.usuario} -> "
            f"{self.oportunidade}"
        )


class Favorito(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="favoritos_connecto",
    )
    oportunidade = models.ForeignKey(
        Oportunidade,
        on_delete=models.CASCADE,
        related_name="favoritos",
    )
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["usuario", "oportunidade"],
                name="favorito_usuario_oportunidade_unico",
            )
        ]


class HistoricoStatusCandidatura(models.Model):

    candidatura = models.ForeignKey(
        Candidatura,
        on_delete=models.CASCADE,
        related_name="historico_status",
    )

    status_anterior = models.CharField(
        max_length=30,
        blank=True,
    )

    status_novo = models.CharField(
        max_length=30,
        choices=Candidatura.STATUS_CHOICES,
    )

    alterado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    observacao = models.CharField(
        max_length=300,
        blank=True,
    )

    criado_em = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = [
            "criado_em",
            "id",
        ]

    def __str__(self):
        return (
            f"{self.candidatura} - "
            f"{self.get_status_novo_display()}"
        )


class VagaDescartada(models.Model):

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="vagas_descartadas_connecto",
    )
    oportunidade = models.ForeignKey(
        Oportunidade,
        on_delete=models.CASCADE,
        related_name="descartes_match",
    )
    criada_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["usuario", "oportunidade"],
                name="descarte_usuario_oportunidade_unico",
            )
        ]


class Conversa(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="conversas_connecto",
    )
    oportunidade = models.ForeignKey(
        Oportunidade,
        on_delete=models.CASCADE,
        related_name="conversas",
    )
    criada_em = models.DateTimeField(auto_now_add=True)
    atualizada_em = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["usuario", "oportunidade"],
                name="conversa_usuario_oportunidade_unica",
            )
        ]
        ordering = ["-atualizada_em"]

    def __str__(self):
        return f"{self.usuario} x {self.oportunidade.empresa}"


class Mensagem(models.Model):
    AUTORES = [
        ("empresa", _("Empresa")),
        ("candidato", _("Candidato")),
    ]

    conversa = models.ForeignKey(
        Conversa,
        on_delete=models.CASCADE,
        related_name="mensagens",
    )

    autor = models.CharField(max_length=20, choices=AUTORES)
    texto = models.TextField()
    criada_em = models.DateTimeField(auto_now_add=True)
    lida_pelo_candidato = models.BooleanField(default=False)

    class Meta:
        ordering = ["criada_em", "id"]

    def __str__(self):
        return f"{self.get_autor_display()}: {self.texto[:40]}"


class Notificacao(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notificacoes_connecto",
    )
    candidatura = models.ForeignKey(
        Candidatura,
        on_delete=models.CASCADE,
        related_name="notificacoes",
    )
    criada_em = models.DateTimeField(auto_now_add=True)
    entregue = models.BooleanField(default=False)
    lida = models.BooleanField(default=False)

    class Meta:
        ordering = ["-criada_em", "-id"]


class PushSubscription(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="push_subscriptions",
    )

    endpoint = models.CharField(
        max_length=1000,
        unique=True,
    )

    p256dh = models.TextField()
    auth = models.TextField()

    ativa = models.BooleanField(default=True)

    criada_em = models.DateTimeField(auto_now_add=True)
    atualizada_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.usuario.username} - {self.endpoint[:40]}"


class SolicitacaoSuporte(models.Model):
    TIPO_CANDIDATO = "candidato"
    TIPO_EMPREGADOR = "empregador"
    TIPOS_CONTA = [
        (TIPO_CANDIDATO, _("Candidato")),
        (TIPO_EMPREGADOR, _("Empregador")),
    ]

    STATUS_ABERTA = "aberta"
    STATUS_ANALISE = "em_analise"
    STATUS_RESOLVIDA = "resolvida"
    STATUS_CHOICES = [
        (STATUS_ABERTA, _("Aberta")),
        (STATUS_ANALISE, _("Em análise")),
        (STATUS_RESOLVIDA, _("Resolvida")),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="solicitacoes_suporte",
    )
    empresa = models.ForeignKey(
        "Empresa",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="solicitacoes_suporte",
    )
    tipo_conta = models.CharField(
        max_length=20,
        choices=TIPOS_CONTA,
        default=TIPO_CANDIDATO,
    )
    assunto = models.CharField(max_length=120)
    mensagem = models.TextField(max_length=3000)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_ABERTA,
    )
    email_enviado = models.BooleanField(default=False)
    criada_em = models.DateTimeField(auto_now_add=True)
    atualizada_em = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-criada_em", "-id"]
        verbose_name = _("Solicitação de suporte")
        verbose_name_plural = _("Solicitações de suporte")

    def __str__(self):
        return f"#{self.pk} - {self.assunto}"