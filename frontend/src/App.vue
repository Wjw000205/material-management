<template>
  <section v-if="authChecking || !currentUser" class="login-shell linear-login" id="screenshot-root">
    <div class="login-grid-bg"></div>
    <div class="login-material-orbit" aria-hidden="true">
      <span></span>
      <span></span>
      <span></span>
      <span></span>
      <i></i>
    </div>
    <div class="login-brand-panel">
      <div class="login-mark">
        <el-icon><MaterialLattice /></el-icon>
      </div>
      <p class="eyebrow">New Material R&D Project Intelligence</p>
      <h1>新材料研发项目智能管理系统软件 V1.0</h1>
      <p>围绕立项、材料设计、实验制备、表征测试、中试转化构建项目主线，并记录测试来源与阶段评审。</p>
      <div class="login-material-strip">
        <span>固态电解质</span>
        <span>高镍正极</span>
        <span>陶瓷复合</span>
        <span>中试放大</span>
      </div>

    </div>

    <form class="login-panel" @submit.prevent="submitLogin">
      <p class="eyebrow">系统登录</p>
      <h2>进入项目研发驾驶舱</h2>
      <span class="login-panel-subtitle">接入项目、材料、实验、测试与阶段门智能协同。</span>
      <label>
        <span>账号</span>
        <input v-model.trim="loginForm.username" autocomplete="username" placeholder="请输入账号" />
      </label>
      <label>
        <span>密码</span>
        <input v-model="loginForm.password" autocomplete="current-password" type="password" placeholder="请输入密码" />
      </label>
      <button class="login-submit" type="submit" :disabled="loginLoading || authChecking">
        {{ loginLoading || authChecking ? '正在校验...' : '登录系统' }}
      </button>
      <p v-if="loginError" class="login-error">{{ loginError }}</p>
      <div v-if="demoMode" class="login-demo-account">
        <span>演示账号</span>
        <strong>admin / admin123</strong>
      </div>
    </form>
  </section>

  <ResearchBusinessWorkspace v-else-if="!demoMode" :key="currentUser.username" :user="currentUser"
    :uploads="dataUploads" :loading-uploads="dataUploadLoading" :uploading="dataUploadUploading"
    :upload-error="dataUploadError" :upload-id="selectedDataUploadId"
    @logout="logout" @refresh-uploads="loadDataUploads" @upload="uploadMaterialDataFile"
    @select-upload="selectedDataUploadId = $event" @download="downloadMaterialDataFile" @remove="removeMaterialDataFile" />

  <div v-else class="app-shell linear-shell" :class="{ 'cockpit-shell': isCockpitPage }" id="screenshot-root">
    <aside class="sidebar" :class="{ collapsed }">
      <div class="brand">
        <div class="brand-mark">
          <el-icon><MaterialLattice /></el-icon>
        </div>
        <div v-if="!collapsed" class="brand-copy">
          <strong>新材料研发项目</strong>
          <span>管理系统 · AI协同</span>
        </div>
      </div>

      <button class="collapse-button" type="button" @click="collapsed = !collapsed">
        <el-icon><component :is="collapseIcon" /></el-icon>
        <span v-if="!collapsed">{{ collapsed ? '展开' : '收起' }}</span>
      </button>

      <button v-if="!collapsed" class="logout-button" type="button" @click="logout">
        <span>{{ currentUser?.name || currentUser?.username }}</span>
        <em>退出</em>
      </button>

      <nav class="menu">
        <section
          v-for="group in groups"
          :key="group.category"
          class="menu-group"
          :style="{ '--group-accent': groupAccent(group.category) }"
        >
          <button
            v-if="!collapsed"
            class="menu-title"
            type="button"
            :aria-expanded="!isMenuGroupCollapsed(group.category)"
            @click="toggleMenuGroup(group.category)"
          >
            <span>
              <el-icon><component :is="categoryIcon(group.category)" /></el-icon>
              {{ group.category }}
            </span>
            <span class="menu-title-meta">
              <em>{{ group.items.length }}</em>
              <i class="menu-title-chevron" aria-hidden="true"></i>
            </span>
          </button>
          <div v-if="collapsed || !isMenuGroupCollapsed(group.category)" class="menu-items">
            <button
              v-for="item in group.items"
              :key="item.key"
              class="menu-item"
              :class="{ active: activeKey === item.key }"
              :style="{ '--item-accent': item.accent || '#22c1b8' }"
              type="button"
              :title="item.title"
              @click="selectModule(item.key)"
            >
              <span class="menu-icon">
                <el-icon><component :is="moduleIcon(item)" /></el-icon>
              </span>
              <span v-if="!collapsed" class="menu-label">{{ item.title }}</span>
              <span v-if="!collapsed" class="menu-indicator"></span>
            </button>
          </div>
        </section>
      </nav>
    </aside>

    <main
      ref="workspaceRef"
      class="workspace"
      :class="[
        { 'cockpit-workspace': isCockpitPage, 'compact-special-page': isSpecializedPage },
        `page-family-${pageVisualFamily}`,
        `page-header-family-${pageHeaderFamily}`,
      ]"
    >
      <section
        v-if="!currentPage"
        :key="`route-state-${activeKey}`"
        class="page-route-state"
        :class="{ 'is-loading': activePageLoading, 'is-error': activePageError }"
        :aria-busy="activePageLoading"
      >
        <div class="page-route-state-mark" aria-hidden="true"><i></i><i></i><i></i></div>
        <span>{{ activePageLoading ? '正在接入材料研发数据' : '页面数据暂未就绪' }}</span>
        <strong>{{ activeModule.title || '新材料研发工作台' }}</strong>
        <p v-if="activePageError">{{ activePageError }}</p>
        <p v-else>正在同步项目、材料、实验与阶段门信息。</p>
        <button v-if="activePageError" type="button" @click="retryActivePage">重新加载</button>
      </section>

      <VisualPanel
        v-else-if="isCockpitPage"
        :key="pageAnimationKey"
        class="cockpit-fullscreen"
        :model="visualModel"
        :module="activeModule"
        :context="activeResearchContext"
        :cache-user="currentUser.username"
        :data-uploads="dataUploads"
        :data-upload-loading="dataUploadLoading"
        :data-upload-uploading="dataUploadUploading"
        :data-upload-error="dataUploadError"
        :selected-data-upload-id="selectedDataUploadId"
        @navigate="selectModule"
        @select-object="setResearchContext"
        @analyze-project="analyzeProjectPortfolio"
        @analyze-initiation="analyzeMaterialInitiation"
        @analyze-task="analyzeMaterialTaskDispatch"
        @analyze-budget="analyzeMaterialBudget"
        @analyze-ai-workspace="analyzeMaterialAiWorkspace"
        @analyze-milestone="analyzeMilestoneDeviation"
        @analyze-risk="analyzeMaterialRiskClosure"
        @upload-data-file="uploadMaterialDataFile"
        @refresh-data-uploads="loadDataUploads"
        @select-data-upload="selectedDataUploadId = $event"
        @download-data-upload="downloadMaterialDataFile"
        @remove-data-upload="removeMaterialDataFile"
      />

      <section
        v-else-if="isWorkbenchPage"
        :key="pageAnimationKey"
        class="workbench-page linear-workspace"
        :class="{ 'overview-workbench-page': workbench.overviewOps }"
      >
        <header class="workbench-page-header workspace-header">
          <div>
            <p class="eyebrow">{{ workbench.category || activeModule.category }} / {{ pageWorkflow.activeStage.phase }}</p>
            <h1>{{ workbench.title || activeModule.title }}</h1>
            <p>{{ activeModule.focus }}</p>
          </div>
          <div class="top-actions">
            <el-button :icon="Search" :title="researchSearchButtonTitle" @click="openMaterialSearch">
              {{ researchSearchButtonLabel }}
            </el-button>
            <el-button type="primary" :icon="ChatDotRound" :loading="aiLoading" @click="sendAi">AI研判</el-button>
            <el-button class="home-logout-button" :icon="SwitchButton" @click="logout">注销</el-button>
          </div>
        </header>

        <MaterialLifecycleRail
          :module="activeModule"
          :model="visualModel"
          :context="activeResearchContext"
          @navigate="selectModule"
          @analyze="analyzeWorkflowStage"
        />

        <MaterialComparisonWorkspace
          v-if="materialComparison"
          :comparison="materialComparison"
          @close="materialComparison = null"
          @select-object="selectComparisonObject"
        />

        <ResearchContextBar
          v-if="activeResearchContext && !materialComparison"
          :context="activeResearchContext"
          :routes="researchContextRoutes"
          :active-key="activeKey"
          :compatibility="researchContextCompatibility"
          :expanded="researchObjectExpanded"
          @navigate="selectModule"
          @clear="clearResearchContext"
          @resolve="resolveResearchContextCompatibility"
          @toggle="toggleResearchObjectWorkspace"
        />

        <ResearchObjectWorkspace
          v-if="activeResearchContext && !materialComparison && researchObjectExpanded"
          :key="activeResearchContext.id"
          :profile="researchObjectProfile"
          :loading="researchProfileLoading"
          @navigate="selectModule"
          @select-object="setResearchContext"
          @action="handleResearchAction"
          @analyze="analyzeMaterialRelationship"
          @analyze-gate="analyzeStageGate"
        />

        <BusinessOperationPanel v-if="operationTemplate && !materialComparison" />

        <div v-if="workbench.overviewOps" class="overview-workbench-grid">
          <section class="overview-ops-main">
            <div class="overview-filter-strip">
              <article v-for="field in workbench.overviewOps.focusFilters" :key="field.label">
                <span>{{ field.label }}</span>
                <strong>{{ field.count }}</strong>
                <em>{{ field.value }}</em>
              </article>
            </div>

            <section class="overview-flow-board">
              <div class="workbench-block-title">
                <span>项目组合执行状态</span>
                <em>立项 / 里程碑 / 实验 / 风险 / AI协同</em>
              </div>
              <div class="overview-lanes">
                <article v-for="lane in workbench.overviewOps.lanes" :key="lane.name" :style="{ '--lane-accent': lane.accent }">
                  <span>{{ lane.name }}</span>
                  <strong>{{ lane.value }}</strong>
                  <p>{{ lane.text }}</p>
                </article>
              </div>
            </section>

            <section class="overview-queue-panel">
              <div class="workbench-block-title">
                <span>项目任务队列</span>
                <em>按里程碑、风险和复核优先级排序</em>
              </div>
              <div class="overview-queue-list">
                <article v-for="item in workbench.overviewOps.queue" :key="item.code">
                  <span>{{ item.code }}</span>
                  <strong>{{ item.title }}</strong>
                  <em>{{ item.tag }}</em>
                  <i class="value-fill" :style="{ width: `${item.progress}%` }"></i>
                  <b>{{ item.progress }}%</b>
                </article>
              </div>
            </section>
          </section>

          <aside class="overview-ops-side">
            <section class="overview-ai-console">
              <div class="workbench-block-title">
                <span>AI工作指令</span>
                <em>{{ workbench.ai.preview.tool }}</em>
              </div>
              <textarea
                v-model="chatInput"
                class="workbench-textarea overview-ai-input"
                :placeholder="instructionPlaceholder"
              ></textarea>
              <div class="overview-command-list">
                <button v-for="task in workbench.overviewOps.aiQueue" :key="task" type="button" @click="applyHint(task)">
                  {{ task }}
                </button>
              </div>
              <div class="ai-actions">
                <el-button type="primary" :icon="ChatDotRound" :loading="aiLoading" @click="sendAi">发送给AI</el-button>
                <el-button :icon="Document" @click="applyDefaultPrompt">套用指令</el-button>
              </div>
              <AiResultView
                ref="aiResultRef"
                compact
                :loading="aiLoading"
                :status="agentResultStatus"
                :answer="aiResult.answer"
                :tool-label="aiToolDisplayName"
                :output-label="aiOutputLabel"
                :destination="aiResultDestination"
                :notice="agentNotice"
                :technical-data="aiResult.data"
                :details-open="aiDetailsOpen"
                :links="aiRecommendedLinks"
                @toggle-details="aiDetailsOpen = !aiDetailsOpen"
                @navigate="selectModule"
              >
                <template v-if="aiChartSpec" #visual>
                  <AiToolChart :spec="aiChartSpec" />
                </template>
                <template v-if="agentDrafts.length" #content>
                  <AgentDraftList />
                </template>
              </AiResultView>
            </section>

            <section class="overview-alert-panel">
              <div class="workbench-block-title">
                <span>本地预览与复核</span>
                <em>{{ workbench.overviewOps.alerts.length }} 项</em>
              </div>
              <article v-for="alert in workbench.overviewOps.alerts" :key="alert.title">
                <span>{{ alert.title }}</span>
                <strong>{{ alert.value }}</strong>
                <em>{{ alert.level }}</em>
              </article>
            </section>
          </aside>
        </div>

        <div v-else class="workbench-page-grid">
          <section class="workbench-main">
            <div class="workbench-fields">
              <article v-for="field in workbench.fields" :key="field.label" class="workbench-field">
                <span>{{ field.label }}</span>
                <strong>{{ field.value }}</strong>
              </article>
            </div>

            <section class="workbench-block">
              <div class="workbench-block-title">
                <span>研发记录</span>
                <em>{{ workbench.records.length }} 条</em>
              </div>
              <div class="record-list workbench-record-grid">
                <article v-for="record in workbench.records" :key="record.name" class="record-item">
                  <strong>{{ record.name }}</strong>
                  <span>{{ record.material }}</span>
                  <em>{{ record.stage }} / {{ record.result }}</em>
                </article>
              </div>
            </section>
          </section>

          <section class="workbench-block ai-workbench">
            <div class="workbench-block-title">
              <span>AI工具调用</span>
              <em>{{ workbench.ai.preview.tool }}</em>
            </div>
            <textarea
              v-model="chatInput"
              class="workbench-textarea"
              :placeholder="instructionPlaceholder"
            ></textarea>
            <div class="ai-hints">
              <button v-for="hint in workbench.ai.hints" :key="hint" type="button" @click="applyHint(hint)">
                {{ hint }}
              </button>
            </div>
            <div class="ai-actions">
              <el-button type="primary" :icon="ChatDotRound" :loading="aiLoading" @click="sendAi">发送给AI</el-button>
              <el-button :icon="Document" @click="applyDefaultPrompt">套用指令</el-button>
            </div>
            <AiResultView
              ref="aiResultRef"
              compact
              :loading="aiLoading"
              :status="agentResultStatus"
              :answer="aiResult.answer"
              :tool-label="aiToolDisplayName"
              :output-label="aiOutputLabel"
              :destination="aiResultDestination"
              :notice="agentNotice"
              :technical-data="aiResult.data"
              :details-open="aiDetailsOpen"
              :links="aiRecommendedLinks"
              @toggle-details="aiDetailsOpen = !aiDetailsOpen"
              @navigate="selectModule"
            >
              <template v-if="aiChartSpec" #visual>
                <AiToolChart :spec="aiChartSpec" />
              </template>
              <template v-if="agentDrafts.length" #content>
                <AgentDraftList />
              </template>
            </AiResultView>
          </section>
        </div>
      </section>

      <template v-else>
        <header class="topbar workspace-header">
          <div>
            <p class="eyebrow">{{ activeModule.category }} / {{ pageWorkflow.activeStage.phase }}</p>
            <h1>{{ activeModule.title }}</h1>
            <p>{{ activeModule.focus }}</p>
          </div>
          <div class="top-actions">
            <el-button :icon="Search" :title="researchSearchButtonTitle" @click="openMaterialSearch">
              {{ researchSearchButtonLabel }}
            </el-button>
            <el-button type="primary" :icon="ChatDotRound" :loading="aiLoading" @click="sendAi">AI研判</el-button>
            <el-button class="home-logout-button" :icon="SwitchButton" @click="logout">注销</el-button>
          </div>
        </header>

        <MaterialLifecycleRail
          :module="activeModule"
          :model="visualModel"
          :context="activeResearchContext"
          @navigate="selectModule"
          @analyze="analyzeWorkflowStage"
        />

        <section
          v-if="workbench.ai?.hints?.length && !materialComparison"
          class="page-ai-action-strip"
          aria-label="本页智能研判"
          :aria-busy="aiLoading"
        >
          <span>
            <el-icon><MagicStick /></el-icon>
            本页智能研判
          </span>
          <button
            v-for="hint in workbench.ai.hints"
            :key="hint"
            type="button"
            :disabled="aiLoading"
            @click="runAiHint(hint)"
          >
            <span>{{ hint }}</span>
            <el-icon><ArrowRight /></el-icon>
          </button>
        </section>

        <MaterialComparisonWorkspace
          v-if="materialComparison"
          :comparison="materialComparison"
          @close="materialComparison = null"
          @select-object="selectComparisonObject"
        />

        <ResearchContextBar
          v-if="activeResearchContext && !materialComparison"
          :context="activeResearchContext"
          :routes="researchContextRoutes"
          :active-key="activeKey"
          :compatibility="researchContextCompatibility"
          :expanded="researchObjectExpanded"
          @navigate="selectModule"
          @clear="clearResearchContext"
          @resolve="resolveResearchContextCompatibility"
          @toggle="toggleResearchObjectWorkspace"
        />

        <ResearchObjectWorkspace
          v-if="activeResearchContext && !materialComparison && researchObjectExpanded"
          :key="activeResearchContext.id"
          :profile="researchObjectProfile"
          :loading="researchProfileLoading"
          @navigate="selectModule"
          @select-object="setResearchContext"
          @action="handleResearchAction"
          @analyze="analyzeMaterialRelationship"
          @analyze-gate="analyzeStageGate"
        />

        <section v-if="!materialComparison" class="metric-grid metric-strip" :key="pageAnimationKey">
          <el-tooltip
            v-for="metric in metricCards"
            :key="metric.raw"
            placement="bottom-start"
            :show-after="180"
            :content="metricTooltip(metric)"
          >
            <article
              class="metric-card"
              :class="[
                `metric-${metric.kind}`,
                `metric-variant-${metric.variant}`,
                metric.benchmark ? `metric-benchmark-${metric.benchmark.tone}` : '',
              ]"
              :style="{ '--metric-accent': metric.accent }"
              tabindex="0"
              :role="metric.benchmark ? 'button' : undefined"
              :aria-pressed="metric.benchmark ? selectedMetricRaw === metric.raw : undefined"
              @click="metric.benchmark && toggleMetricInspector(metric)"
              @keydown.enter.prevent="metric.benchmark && toggleMetricInspector(metric)"
              @keydown.space.prevent="metric.benchmark && toggleMetricInspector(metric)"
            >
              <span>{{ metric.label }}</span>
              <span
                v-if="metric.benchmark"
                class="metric-verdict"
                :class="`is-${metric.benchmark.tone}`"
              >
                <b>{{ metric.benchmark.verdict }}</b>
                <i>{{ metric.benchmark.displayTarget }}</i>
              </span>
              <strong>{{ metric.value }}</strong>
              <em>{{ metric.caption }}</em>
              <div class="metric-track">
                <i class="value-fill" :style="{ width: `${metric.progress}%` }"></i>
              </div>
              <small>{{ metric.detail }}</small>
            </article>
          </el-tooltip>
        </section>

        <section
          v-if="selectedMetricCard?.benchmark && !materialComparison"
          class="material-metric-inspector"
          :class="`is-${selectedMetricCard.benchmark.tone}`"
          aria-live="polite"
        >
          <div class="material-metric-inspector-identity">
            <span>性能判定 / {{ selectedMetricCard.label }}</span>
            <strong>{{ selectedMetricCard.value }}</strong>
            <em>{{ selectedMetricCard.benchmark.verdict }}</em>
          </div>
          <dl>
            <div>
              <dt>目标规格</dt>
              <dd>{{ selectedMetricCard.benchmark.target }}</dd>
            </div>
            <div>
              <dt>目标偏差</dt>
              <dd>{{ selectedMetricCard.benchmark.delta }}</dd>
            </div>
            <div>
              <dt>证据来源</dt>
              <dd>{{ selectedMetricCard.detail }}</dd>
            </div>
          </dl>
          <div class="material-metric-inspector-actions">
            <el-button :icon="ChatDotRound" :loading="aiLoading" @click="analyzeMetricDeviation(selectedMetricCard)">
              AI偏差分析
            </el-button>
            <el-button :icon="RefreshRight" @click="requestMetricRetest(selectedMetricCard)">
              发起复测
            </el-button>
            <button
              type="button"
              title="关闭性能判读"
              aria-label="关闭性能判读"
              @click="selectedMetricRaw = ''"
            >
              <el-icon><Close /></el-icon>
            </button>
          </div>
        </section>

        <BusinessOperationPanel v-if="operationTemplate && !materialComparison" />

        <AiResultView
          v-if="hasAiInteraction"
          ref="aiResultRef"
          class="workspace-section"
          :loading="aiLoading"
          :status="agentResultStatus"
          :answer="aiResult.answer"
          :tool-label="aiToolDisplayName"
          :output-label="aiOutputLabel"
          :destination="aiResultDestination"
          :notice="agentNotice"
          :technical-data="aiResult.data"
          :details-open="aiDetailsOpen"
          :links="aiRecommendedLinks"
          @toggle-details="aiDetailsOpen = !aiDetailsOpen"
          @navigate="selectModule"
        >
          <template v-if="aiChartSpec" #visual>
            <AiToolChart :spec="aiChartSpec" />
          </template>
          <template v-if="agentDrafts.length" #content>
            <AgentDraftList />
          </template>
        </AiResultView>

        <VisualPanel
          :key="pageAnimationKey"
          :model="visualModel"
          :module="activeModule"
          :context="activeResearchContext"
          :cache-user="currentUser.username"
          :data-uploads="dataUploads"
          :data-upload-loading="dataUploadLoading"
          :data-upload-uploading="dataUploadUploading"
          :data-upload-error="dataUploadError"
          :selected-data-upload-id="selectedDataUploadId"
          @navigate="selectModule"
          @select-object="setResearchContext"
          @analyze-project="analyzeProjectPortfolio"
          @analyze-initiation="analyzeMaterialInitiation"
          @analyze-task="analyzeMaterialTaskDispatch"
          @analyze-budget="analyzeMaterialBudget"
          @analyze-ai-workspace="analyzeMaterialAiWorkspace"
          @analyze-milestone="analyzeMilestoneDeviation"
          @analyze-risk="analyzeMaterialRiskClosure"
          @upload-data-file="uploadMaterialDataFile"
          @refresh-data-uploads="loadDataUploads"
          @select-data-upload="selectedDataUploadId = $event"
          @download-data-upload="downloadMaterialDataFile"
          @remove-data-upload="removeMaterialDataFile"
        />

        <section class="panel trace-panel workspace-section">
          <div class="panel-title">
            <div>
              <p>研发闭环</p>
              <h2>{{ traceTitle }}</h2>
            </div>
            <el-icon><Setting /></el-icon>
          </div>
          <div class="trace-steps process-timeline">
            <div v-for="step in traceSteps" :key="step.title" class="trace-step">
              <span>{{ step.no }}</span>
              <strong>{{ step.title }}</strong>
              <p>{{ step.text }}</p>
            </div>
          </div>
        </section>
      </template>
    </main>

    <el-drawer
      v-model="materialSearchOpen"
      class="material-search-drawer"
      direction="rtl"
      size="min(720px, 96vw)"
      :with-header="false"
      @opened="focusMaterialSearch"
    >
      <section class="material-search-shell">
        <header class="material-search-header">
          <div>
            <p>Research Object Intelligence Index</p>
            <h2>{{ pageResearchScope.title }}</h2>
            <span>{{ pageResearchScope.description }}</span>
          </div>
          <button type="button" title="关闭" aria-label="关闭材料检索" @click="materialSearchOpen = false">
            <el-icon><Close /></el-icon>
          </button>
        </header>

        <form class="material-search-form" @submit.prevent="runMaterialSearch">
          <el-icon><Search /></el-icon>
          <input
            ref="materialSearchInputRef"
            v-model="materialSearchQuery"
            type="search"
            autocomplete="off"
            :placeholder="pageResearchScope.placeholder"
          />
          <button type="submit" :disabled="materialSearchLoading">
            {{ materialSearchLoading ? '检索中' : '检索' }}
          </button>
        </form>

        <nav class="material-search-scopes" aria-label="检索数据类型">
          <button
            v-for="facet in materialSearchFacets"
            :key="facet.key"
            type="button"
            :class="{ active: materialSearchScope === facet.key }"
            @click="setMaterialSearchScope(facet.key)"
          >
            <span>{{ facet.label }}</span>
            <em>{{ facet.count }}</em>
          </button>
        </nav>

        <div v-if="!materialSearchQuery" class="material-search-suggestions">
          <span>研发热点</span>
          <button
            v-for="suggestion in materialSearchResponse.suggestions"
            :key="suggestion"
            type="button"
            @click="applyMaterialSearchSuggestion(suggestion)"
          >{{ suggestion }}</button>
        </div>

        <section class="material-search-results" aria-live="polite">
          <header>
            <strong>{{ materialSearchSummary }}</strong>
            <span>{{ materialSearchScopeLabel }}</span>
          </header>

          <div v-if="materialSearchLoading" class="material-search-loading">
            <i v-for="index in 5" :key="index"></i>
          </div>

          <div v-else-if="materialSearchResponse.results.length" class="material-search-result-list">
            <article
              v-for="result in materialSearchResponse.results"
              :key="`${result.entity_type}-${result.id}`"
              class="material-search-result"
              :class="{ selected: isMaterialCompareSelected(result.id) }"
            >
              <label class="material-result-compare" :title="`将${result.title}加入对比`">
                <input
                  type="checkbox"
                  :checked="isMaterialCompareSelected(result.id)"
                  :disabled="materialCompareSelection.length >= 4 && !isMaterialCompareSelected(result.id)"
                  @change="toggleMaterialCompare(result, $event.target.checked)"
                />
                <span>{{ isMaterialCompareSelected(result.id) ? '已选' : '对比' }}</span>
              </label>
              <button class="material-result-open" type="button" @click="openMaterialSearchResult(result)">
                <span class="material-result-type" :data-type="result.entity_type">
                  <el-icon><component :is="materialSearchResultIcon(result.entity_type)" /></el-icon>
                  {{ result.type_label }}
                </span>
                <div class="material-result-main">
                  <span>{{ result.id }}</span>
                  <strong>{{ result.title }}</strong>
                  <p>{{ result.description }}</p>
                  <div>
                    <em>{{ result.family }}</em>
                    <em>{{ result.stage }}</em>
                    <em>{{ result.status }}</em>
                  </div>
                </div>
                <div class="material-result-metrics">
                  <span v-for="metric in result.metrics" :key="metric">{{ metric }}</span>
                </div>
                <el-icon class="material-result-arrow"><ArrowRight /></el-icon>
              </button>
            </article>
          </div>

          <div v-else class="material-search-empty">
            <strong>没有匹配的研发对象</strong>
            <span>当前索引中未发现对应材料、配方、样品、批次、表征或测试证据。</span>
          </div>
        </section>

        <footer v-if="materialCompareSelection.length" class="material-compare-tray">
          <div>
            <strong>对比队列 {{ materialCompareSelection.length }} / 4</strong>
            <span>{{ materialCompareSelection.map((item) => item.title).join(' / ') }}</span>
          </div>
          <button type="button" @click="clearMaterialCompareSelection">清空</button>
          <button
            class="material-compare-run"
            type="button"
            :disabled="materialCompareSelection.length < 2 || materialCompareLoading"
            @click="runMaterialComparison"
          >
            {{ materialCompareLoading ? '对比中' : '开始对比' }}
          </button>
        </footer>
      </section>
    </el-drawer>
  </div>
</template>

<script setup>
import axios from 'axios'
import ResearchBusinessWorkspace from './components/ResearchBusinessWorkspace.vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { computed, defineComponent, h, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import {
  ArrowRight,
  ChatDotRound,
  Close,
  Collection,
  DataAnalysis,
  DataBoard,
  Document,
  Expand,
  Files,
  Finished,
  Fold,
  Grid as MaterialLattice,
  Histogram,
  MagicStick,
  Monitor,
  Notebook,
  Odometer,
  OfficeBuilding,
  Operation,
  Platform,
  RefreshRight,
  Search,
  SetUp,
  Setting,
  Stopwatch,
  SwitchButton,
  TrendCharts,
} from '@element-plus/icons-vue'
import AiResultView from './components/AiResultView.vue'
import MaterialComparisonWorkspace from './components/MaterialComparisonWorkspace.vue'
import MaterialLifecycleRail from './components/MaterialLifecycleRail.vue'
import ResearchContextBar from './components/ResearchContextBar.vue'
import ResearchObjectWorkspace from './components/ResearchObjectWorkspace.vue'
import VisualPanel from './components/VisualPanel.vue'
import { evaluateMaterialMetric } from './data/materialBenchmarks.js'
import { enrichMaterialVisualModel, materialSemanticsFor } from './data/materialSemantics.js'
import { materialWorkflowFor } from './data/materialWorkflows.js'
import {
  researchContextCompatibilityFor,
  researchScopeForModule,
  shouldUseResearchObjectMetrics,
} from './data/researchObjectScopes.js'
import { pageHeaderFamilyForModule, visualFamilyForModel } from './data/visualFamilies.js'

const defaultPreview = {
  tool: 'local-preview',
  answer: '等待后端页面数据。',
  data: '{}',
}

const emptyModule = {
  key: 'loading',
  title: '新材料研发',
  category: '研发驾驶舱',
  focus: '正在从后端加载新材料研发项目数据',
  metrics: ['材料对象 0', '研发证据 0', '决策状态 0'],
  index: 1,
  owner: '材料研发部',
  status: '加载中',
  accent: '#22c1b8',
  pageType: 'module',
}

const emptyVisual = {
  type: 'specialized',
  title: '新材料研发数据加载',
  subtitle: '等待后端接口返回页面模型',
  mainKind: 'default',
  layout: 'backend',
  metrics: [],
  steps: [],
  series: [],
  matrix: [],
  lanes: [],
  records: [],
}

const emptyWorkbench = {
  title: '总览工作台',
  category: '研发驾驶舱',
  fields: [],
  records: [],
  ai: {
    hints: [],
    preview: defaultPreview,
  },
  overviewOps: null,
}

const AUTH_TOKEN_KEY = 'new_material_auth_token'
const RESEARCH_CONTEXT_KEY = 'new_material_research_context'
const researchRouteProfiles = {
  material: [
    { key: 'material-library', label: '配方' },
    { key: 'sample-tracking', label: '样品' },
    { key: 'batch-records', label: '批次' },
    { key: 'property-tests', label: '测试' },
  ],
  formula: [
    { key: 'material-library', label: '配方' },
    { key: 'sample-tracking', label: '样品' },
    { key: 'batch-records', label: '批次' },
    { key: 'characterization', label: '结构' },
  ],
  project: [
    { key: 'project-portfolio', label: '组合' },
    { key: 'task-kanban', label: '任务' },
    { key: 'milestone-gantt', label: '里程碑' },
    { key: 'risk-alert', label: '风险' },
  ],
  sample: [
    { key: 'sample-tracking', label: '流转' },
    { key: 'batch-records', label: '批次' },
    { key: 'characterization', label: '表征' },
    { key: 'property-tests', label: '测试' },
  ],
  batch: [
    { key: 'batch-records', label: '批次' },
    { key: 'process-parameters', label: '工艺' },
    { key: 'property-tests', label: '测试' },
    { key: 'data-quality', label: '质量' },
  ],
  characterization: [
    { key: 'characterization', label: '表征' },
    { key: 'material-library', label: '配方' },
    { key: 'sample-tracking', label: '样品' },
    { key: 'property-tests', label: '性能' },
  ],
  test: [
    { key: 'property-tests', label: '测试单' },
    { key: 'sample-tracking', label: '样品' },
    { key: 'characterization', label: '表征' },
    { key: 'failure-analysis', label: '失效' },
  ],
}
const initialKey = new URLSearchParams(window.location.search).get('page') || 'overview'
const authChecking = ref(true)
const loginLoading = ref(false)
const loginError = ref('')
const currentUser = ref(null)
const demoMode = ref(false)
let accountGeneration = 0
const loginForm = ref({
  username: '',
  password: '',
})
const collapsed = ref(false)
const collapsedMenuGroups = ref(new Set())
const activeKey = ref(initialKey)
const pageAnimationEpoch = ref(0)
const aiLoading = ref(false)
const loadingPageKeys = ref(new Set())
const pageLoadErrors = ref({})
const workspaceRef = ref(null)
const modules = ref([])
const groups = ref([])
const pageCache = ref({})
const chatInput = ref('')
const aiResult = ref(defaultPreview)
const aiChartSpec = ref(null)
const aiResultRef = ref(null)
const hasAiInteraction = ref(false)
const aiDetailsOpen = ref(false)
const agentRun = ref(null)
const agentDrafts = ref([])
const agentNotice = ref('')
const confirmingDraftId = ref('')
const operationTemplates = ref({})
const operationForms = ref({})
const activeOperation = ref({})
const operationAiInputs = ref({})
const operationLoading = ref(false)
const operationSaving = ref(false)
const operationNotice = ref('')
const operationPanelOpen = ref({})
const dataUploads = ref([])
const dataUploadLoading = ref(false)
const dataUploadUploading = ref(false)
const dataUploadError = ref('')
const selectedDataUploadId = ref('')
const materialSearchOpen = ref(false)
const materialSearchQuery = ref('')
const materialSearchScope = ref('all')
const materialSearchLoading = ref(false)
const materialSearchInputRef = ref(null)
const materialCompareSelection = ref([])
const materialComparison = ref(null)
const materialCompareLoading = ref(false)
const selectedMetricRaw = ref('')
const activeResearchContext = ref(null)
const researchObjectExpanded = ref(false)
const researchObjectProfile = ref(null)
const researchProfileLoading = ref(false)
const materialSearchResponse = ref({
  query: '',
  scope: 'all',
  total: 0,
  facets: [
    { key: 'all', label: '全部', count: 0 },
    { key: 'material', label: '材料体系', count: 0 },
    { key: 'formula', label: '配方版本', count: 0 },
    { key: 'project', label: '研发项目', count: 0 },
    { key: 'sample', label: '样品', count: 0 },
    { key: 'batch', label: '批次', count: 0 },
    { key: 'characterization', label: '结构表征', count: 0 },
    { key: 'test', label: '性能测试', count: 0 },
  ],
  results: [],
  suggestions: ['LLZO', '高镍正极', '石墨烯复合', '中试批次', '导热测试'],
})
let materialSearchTimer
let materialSearchRequestId = 0
let researchProfileRequestId = 0
let navigationEpoch = 0
const pendingPageRequests = new Map()

const currentPage = computed(() => pageCache.value[activeKey.value])
const activePageLoading = computed(() => loadingPageKeys.value.has(activeKey.value))
const activePageError = computed(() => pageLoadErrors.value[activeKey.value] || '')
const pageAnimationKey = computed(() => `page-animation-${activeKey.value}-${pageAnimationEpoch.value}`)
const collapseIcon = computed(() => (collapsed.value ? Expand : Fold))
const activeModule = computed(() => {
  return currentPage.value?.module || modules.value.find((item) => item.key === activeKey.value) || emptyModule
})
const visualModel = computed(() =>
  enrichMaterialVisualModel(currentPage.value?.visual_model || emptyVisual, activeModule.value),
)
const pageVisualFamily = computed(() => visualFamilyForModel(visualModel.value))
const pageHeaderFamily = computed(() => pageHeaderFamilyForModule(activeModule.value, visualModel.value))
const pageWorkflow = computed(() => materialWorkflowFor(activeModule.value, visualModel.value))
const pageResearchScope = computed(() => researchScopeForModule(activeModule.value, visualModel.value))
const researchSearchButtonLabel = computed(() => {
  return activeResearchContext.value ? `已绑定${activeResearchContext.value.type_label}` : pageResearchScope.value.buttonLabel
})
const researchSearchButtonTitle = computed(() => {
  if (activeResearchContext.value) {
    return `当前研发对象：${activeResearchContext.value.title}（${activeResearchContext.value.id}）`
  }
  return `${pageResearchScope.value.title}：${pageResearchScope.value.description}`
})
const researchContextCompatibility = computed(() => {
  return researchContextCompatibilityFor(activeModule.value, visualModel.value, activeResearchContext.value)
})
const usesResearchObjectMetrics = computed(() => {
  return shouldUseResearchObjectMetrics(activeResearchContext.value, activeModule.value)
})
const workbench = computed(() => currentPage.value?.workbench || emptyWorkbench)
const isCockpitPage = computed(() => activeModule.value.pageType === 'cockpit')
const isWorkbenchPage = computed(() => activeModule.value.pageType === 'workbench')
const isSpecializedPage = computed(() => visualModel.value.type === 'specialized')
const aiPrompt = computed(() => currentPage.value?.ai_prompt || '')
const traceSteps = computed(() => currentPage.value?.trace_steps || defaultTraceSteps(activeModule.value))
const traceTitle = computed(() => categoryTraceTitle(activeModule.value))
const operationTemplate = computed(() => operationTemplates.value[activeKey.value] || null)
const operationRecords = computed(() => currentPage.value?.operation_records || [])
const activeOperationKey = computed(() => {
  return activeOperation.value[activeKey.value] || operationTemplate.value?.operations?.[0]?.key || ''
})
const activeOperationDefinition = computed(() => {
  return operationTemplate.value?.operations?.find((item) => item.key === activeOperationKey.value) || null
})
const activeOperationFields = computed(() => {
  return activeOperationDefinition.value?.fields || operationTemplate.value?.fields || []
})
const activeOperationHints = computed(() => {
  return activeOperationDefinition.value?.ai_hints || operationTemplate.value?.ai_hints || []
})
const activeOperationIndex = computed(() => {
  const index = operationTemplate.value?.operations?.findIndex((item) => item.key === activeOperationKey.value) ?? -1
  return index >= 0 ? index : 0
})
const activeOperationRecords = computed(() =>
  operationRecords.value.filter((record) => record.operation_type === activeOperationKey.value),
)
const operationAiInput = computed({
  get() {
    return operationAiInputs.value[activeKey.value]?.[activeOperationKey.value] || ''
  },
  set(value) {
    operationAiInputs.value = {
      ...operationAiInputs.value,
      [activeKey.value]: {
        ...(operationAiInputs.value[activeKey.value] || {}),
        [activeOperationKey.value]: value,
      },
    }
  },
})
const operationAiPlaceholder = computed(() => {
  const placeholder = activeOperationHints.value[0] || '描述要导入、填写、修改或分发的新材料研发信息'
  if (!activeResearchContext.value) return placeholder
  return `围绕「${activeResearchContext.value.title}」：${placeholder}`
})
const materialSearchFacets = computed(() => materialSearchResponse.value.facets || [])
const materialSearchScopeLabel = computed(() => {
  return materialSearchFacets.value.find((item) => item.key === materialSearchScope.value)?.label || '全部'
})
const materialSearchSummary = computed(() => {
  if (materialSearchLoading.value) return '正在读取材料研发索引'
  if (materialSearchQuery.value) return `“${materialSearchQuery.value}”共 ${materialSearchResponse.value.total} 条结果`
  return `研发索引 ${materialSearchResponse.value.total} 条`
})
const researchContextRoutes = computed(() => {
  const context = activeResearchContext.value
  if (!context) return []
  const routes = [...(researchRouteProfiles[context.entity_type] || [])]
  if (context.module_key && !routes.some((item) => item.key === context.module_key)) {
    routes.unshift({ key: context.module_key, label: '对象页' })
  }
  return routes.filter((route) => modules.value.some((item) => item.key === route.key))
})

const instructionPlaceholder = computed(() => {
  const hints = workbench.value.overviewOps?.aiQueue || workbench.value.ai?.hints || []
  if (hints.length) return `可输入指令，或点击下方提示：${hints.slice(0, 2).join(' / ')}`
  return '可输入：生成摘要、补全表单、对比材料、排程实验或生成报表'
})

const agentResultStatus = computed(() => {
  if (aiLoading.value) return '正在分析'
  if (aiChartSpec.value) return '已生成图表'
  if (agentDrafts.value.some((draft) => draft.status === 'confirmed')) return '已写入材料记录'
  if (agentDrafts.value.some((draft) => draft.status === 'pending')) return '待确认草稿'
  if (agentDrafts.value.some((draft) => draft.status === 'discarded')) return '草稿已放弃'
  if (agentRun.value) return '已生成结果'
  return '本地预览'
})

const aiResultDestination = computed(() => {
  if (aiChartSpec.value) return '当前页面可视化结果'
  if (agentDrafts.value.some((draft) => draft.status === 'confirmed')) {
    return `已写入「${activeModule.value.title}」`
  }
  if (agentDrafts.value.every((draft) => draft.status === 'discarded') && agentDrafts.value.length) {
    return '未写入材料记录'
  }
  const pending = agentDrafts.value.find((draft) => draft.status !== 'discarded')
  if (pending) {
    return `确认后写入「${activeModule.value.title}」`
  }
  return '当前页面临时结果'
})

const aiToolDisplayName = computed(() => toolDisplayName(aiResult.value.tool))
const aiOutputLabel = computed(() => {
  if (aiChartSpec.value) return '可视化图表'
  const pendingDraft = agentDrafts.value.find((draft) => draft.status !== 'discarded')
  if (pendingDraft) return draftTypeLabel(pendingDraft.type)
  return '分析结论'
})
const aiRecommendedLinks = computed(() => agentRun.value?.recommended_links || [])

const metricCards = computed(() => {
  const profile = metricProfile(activeModule.value, visualModel.value)
  const objectProperties = researchObjectProfile.value?.properties || []
  if (usesResearchObjectMetrics.value && objectProperties.length) {
    return objectProperties.slice(0, 3).map((metric, index) => {
      const benchmark = evaluateMaterialMetric(activeModule.value, `${metric.label} ${metric.raw}`, index)
      return {
        raw: `${activeResearchContext.value.id}-${metric.key}`,
        kind: profile.kind,
        variant: index + 1,
        label: metric.label,
        value: metric.raw,
        caption: metric.source_title,
        detail: `${metric.source_id} · ${metric.status}`,
        progress: benchmark?.progress ?? metric.progress,
        accent: ['#18a99b', '#4779d8', '#c44975'][index],
        benchmark,
      }
    })
  }
  return activeModule.value.metrics.map((metric, index) => {
    const parts = metricTextParts(metric)
    const benchmark = evaluateMaterialMetric(activeModule.value, metric, index)
    return {
      raw: `${activeModule.value.key}-${metric}`,
      kind: profile.kind,
      variant: index + 1,
      label: profile.labels[index] || parts.label,
      value: parts.value,
      caption: profile.captions[index] || parts.label,
      detail: profile.details[index] || activeModule.value.focus,
      progress: benchmark?.progress ?? metricProgress(metric, activeModule.value.index, index),
      accent: profile.accents[index] || ['#22c1b8', '#3b82f6', '#c24170'][index % 3],
      benchmark,
    }
  })
})

const selectedMetricCard = computed(() => (
  metricCards.value.find((metric) => metric.raw === selectedMetricRaw.value) || null
))

const AgentDraftList = defineComponent({
  name: 'AgentDraftList',
  setup() {
    return () =>
      h('div', { class: 'agent-drafts' }, [
        agentDrafts.value.length
          ? h('div', { class: 'agent-drafts-title' }, [
              h('span', '可执行结果'),
              h('em', `${agentDrafts.value.length} 项待处理`),
            ])
          : null,
        ...agentDrafts.value.map((draft) =>
          h('article', { key: draft.draft_id, class: 'agent-draft-row' }, [
            h('div', { class: 'agent-draft-main' }, [
              h('div', { class: 'agent-draft-title' }, [
                h('strong', draft.title),
                h('em', { class: `status-${draft.status}` }, draftStatusText(draft.status)),
              ]),
              h('p', draftSummary(draft)),
              renderDraftPreview(draft),
            ]),
            h('div', { class: 'agent-draft-actions' }, [
              h(
                'button',
                {
                  class: 'el-button el-button--primary el-button--small',
                  disabled: draft.status !== 'pending' || confirmingDraftId.value === draft.draft_id,
                  onClick: () => confirmAgentDraft(draft),
                },
                confirmingDraftId.value === draft.draft_id ? '正在写入' : '确认并写入',
              ),
              h(
                'button',
                {
                  class: 'el-button el-button--small',
                  disabled: draft.status !== 'pending',
                  onClick: () => discardAgentDraft(draft),
                },
                '暂不采用',
              ),
            ]),
          ]),
        ),
      ])
  },
})

const AiToolChart = defineComponent({
  name: 'AiToolChart',
  props: {
    spec: {
      type: Object,
      required: true,
    },
  },
  setup(props) {
    return () => {
      const spec = props.spec || {}
      return h('div', { class: ['ai-tool-chart', `ai-tool-chart-${spec.chart_type || 'default'}`] }, [
        h('div', { class: 'ai-tool-chart-head' }, [
          h('div', [
            h('strong', spec.title || 'AI工具图表结果'),
            h('span', spec.subtitle || '由注册工具读取数据库后生成'),
          ]),
          h('em', spec.source?.database || 'new_material'),
        ]),
        renderAiToolChartBody(spec),
      ])
    }
  },
})

const BusinessOperationPanel = defineComponent({
  name: 'BusinessOperationPanel',
  setup() {
    return () => {
      const template = operationTemplate.value
      if (!template) return null
      if (!isOperationPanelOpen()) {
        return h('section', { class: 'operation-launcher' }, [
          h('div', [
            h('p', '材料研发记录'),
            h('strong', template.title),
            h('span', template.description),
          ]),
          h('button', { type: 'button', onClick: toggleOperationPanel }, [
            h('em', `${template.operations?.length || 0}类办理`),
            h('b', '展开材料记录'),
          ]),
        ])
      }
      return h('section', { class: 'operation-panel' }, [
        h('div', { class: 'operation-header' }, [
          h('div', [
            h('p', '材料研发办理'),
            h('h2', template.title),
            h('span', template.description),
          ]),
          h('div', { class: 'operation-header-meta' }, [
            h('strong', activeModule.value.title),
            h('em', `${activeOperationFields.value.length} 个字段 / ${operationRecords.value.length} 条记录`),
            h('button', { type: 'button', onClick: toggleOperationPanel }, '收起填写面板'),
          ]),
        ]),
        h(
          'div',
          { class: 'operation-tabs', role: 'tablist', 'aria-label': '业务办理类型' },
          (template.operations || []).map((operation, index) => {
            const status = operationTabStatus(operation)
            const isActive = activeOperationKey.value === operation.key
            return h(
              'button',
              {
                id: `operation-tab-${operation.key}`,
                key: operation.key,
                class: ['operation-tab', { active: isActive }, `is-${status.kind}`],
                type: 'button',
                role: 'tab',
                title: operation.description || operation.label,
                tabindex: isActive ? 0 : -1,
                'aria-selected': isActive,
                'aria-controls': `operation-panel-${operation.key}`,
                'data-operation-key': operation.key,
                'data-status': status.kind,
                onClick: () => setActiveOperation(operation.key),
                onKeydown: (event) => handleOperationTabKeydown(event, index),
              },
              [
                h('span', { class: 'operation-tab-index' }, String(index + 1).padStart(2, '0')),
                h('strong', operation.label),
                h('em', { class: 'operation-tab-status' }, status.label),
              ],
            )
          }),
        ),
        h('div', {
          id: `operation-panel-${activeOperationKey.value}`,
          class: 'operation-mode-summary',
          key: activeOperationKey.value,
          role: 'tabpanel',
          'aria-labelledby': `operation-tab-${activeOperationKey.value}`,
          'aria-live': 'polite',
        }, [
          h('div', [
            h('span', '当前办理流程'),
            h('strong', activeOperationDefinition.value?.label || template.title),
            h('em', activeOperationDefinition.value?.description || template.description),
          ]),
          h('div', { class: 'operation-mode-progress' }, [
            h('span', `流程 ${activeOperationIndex.value + 1} / ${template.operations?.length || 1}`),
            h('i', { style: { '--operation-progress': `${((activeOperationIndex.value + 1) / (template.operations?.length || 1)) * 100}%` } }),
          ]),
        ]),
        h('div', { class: 'operation-content' }, [
          h('div', { class: 'operation-form-area' }, [
            h(
              'div',
              { class: 'operation-form-grid', key: activeOperationKey.value },
              activeOperationFields.value.map((field) => renderOperationField(field)),
            ),
          ]),
          h('aside', { class: 'operation-ai-box' }, [
            h('div', { class: 'operation-ai-title' }, [
              h('strong', 'AI智能填写'),
              h('span', activeOperationLabel(activeOperationKey.value)),
            ]),
            h('textarea', {
              class: 'operation-ai-input',
              value: operationAiInput.value,
              placeholder: operationAiPlaceholder.value,
              onInput: (event) => {
                operationAiInput.value = event.target.value
              },
            }),
            h(
              'div',
              { class: 'operation-hints' },
              activeOperationHints.value.slice(0, 3).map((hint) =>
                h('button', { key: hint, type: 'button', onClick: () => applyOperationHint(hint) }, hint),
              ),
            ),
            h('div', { class: 'operation-actions' }, [
              h(
                'button',
                {
                  class: 'operation-primary',
                  type: 'button',
                  disabled: operationLoading.value,
                  onClick: aiFillOperation,
                },
                operationLoading.value ? 'AI处理中' : activeOperationDefinition.value?.ai_action_label || 'AI智能填写',
              ),
              h(
                'button',
                {
                  type: 'button',
                  disabled: operationSaving.value,
                  onClick: submitOperation,
                },
                operationSaving.value ? '提交中' : activeOperationDefinition.value?.submit_label || '提交保存',
              ),
            ]),
            operationNotice.value ? h('p', { class: 'operation-notice' }, operationNotice.value) : null,
          ]),
        ]),
        h('div', { class: 'operation-records' }, [
          h('div', { class: 'operation-records-title' }, [
            h('strong', `${activeOperationLabel(activeOperationKey.value)}记录`),
            h(
              'span',
              activeOperationRecords.value.length
                ? `${activeOperationRecords.value.length} 条记录，已按当前流程筛选`
                : '当前流程尚无记录，提交后在此追踪',
            ),
          ]),
          h(
            'div',
            { class: 'operation-record-list' },
            activeOperationRecords.value.length
              ? activeOperationRecords.value.slice(0, 4).map((record) =>
                  h('article', { key: record.record_id }, [
                    h('span', operationTypeLabel(record.operation_type)),
                    h('strong', operationRecordSummary(record)),
                    h(
                      'em',
                      `${record.ai_generated ? 'AI辅助' : '人工录入'}${record.research_context?.title ? ` · ${record.research_context.title}` : ''}`,
                    ),
                  ]),
                )
              : [
                  h('article', { class: 'empty-operation-record' }, [
                    h('span', '待写入'),
                    h('strong', `可通过${activeOperationLabel(activeOperationKey.value)}表单或AI辅助生成记录`),
                    h('em', activeOperationDefinition.value?.submit_label || '当前流程'),
                  ]),
                ],
          ),
        ]),
      ])
    }
  },
})

function renderAiToolChartBody(spec) {
  if (spec.chart_type === 'progress') return renderProgressToolChart(spec)
  if (spec.chart_type === 'donut') return renderDonutToolChart(spec)
  if (spec.chart_type === 'line') return renderLineToolChart(spec)
  return renderGroupedBarToolChart(spec)
}

function renderGroupedBarToolChart(spec) {
  const categories = spec.x_axis?.categories || []
  const series = spec.series || []
  const maxValue = Number(spec.y_axis?.max || 100)
  return h('div', { class: 'ai-tool-bar-chart' }, [
    h('div', { class: 'ai-tool-axis-title' }, [
      h('span', spec.y_axis?.name || '得分'),
      h('em', spec.x_axis?.name || '维度'),
    ]),
    ...categories.map((category, index) =>
      h('div', { key: category, class: 'ai-tool-bar-row' }, [
        h('label', category),
        h(
          'div',
          { class: 'ai-tool-series-stack' },
          series.map((item, itemIndex) => {
            const value = Number(item.data?.[index] || 0)
            return h(
              'span',
              {
                key: `${item.name}-${category}`,
                style: {
                  '--bar-width': `${Math.max(8, Math.min(100, (value / maxValue) * 100))}%`,
                  '--series-color': toolSeriesColor(itemIndex),
                },
                title: `${item.name} ${value}`,
              },
              [h('i'), h('em', `${item.name} ${value}`)],
            )
          }),
        ),
      ]),
    ),
  ])
}

function renderLineToolChart(spec) {
  const labels = spec.x_axis?.categories || []
  const series = spec.series || []
  const maxValue = Number(spec.y_axis?.max || 100)
  return h('div', { class: 'ai-tool-line-chart' }, [
    h('div', { class: 'ai-tool-y-axis' }, [
      h('span', maxValue),
      h('span', Math.round(maxValue / 2)),
      h('span', 0),
    ]),
    h(
      'svg',
      {
        viewBox: '0 0 520 210',
        role: 'img',
        'aria-label': spec.title || 'AI工具折线图',
      },
      [
        h('line', { x1: 42, y1: 18, x2: 42, y2: 176, class: 'ai-axis-line' }),
        h('line', { x1: 42, y1: 176, x2: 500, y2: 176, class: 'ai-axis-line' }),
        ...[18, 97, 176].map((y) => h('line', { key: y, x1: 42, y1: y, x2: 500, y2: y, class: 'ai-grid-line' })),
        ...series.map((item, index) =>
          h('polyline', {
            key: item.name,
            points: toolLinePoints(item.data || [], maxValue),
            class: index === 0 ? 'ai-line-primary' : 'ai-line-secondary',
          }),
        ),
        ...labels.map((label, index) =>
          h('text', { key: label, x: toolLineX(index, labels.length), y: 202, class: 'ai-axis-text' }, label),
        ),
      ],
    ),
    h('div', { class: 'ai-tool-legend' }, series.map((item, index) => h('span', { key: item.name }, [h('i', { style: { background: toolSeriesColor(index) } }), item.name]))),
  ])
}

function renderProgressToolChart(spec) {
  return h(
    'div',
    { class: 'ai-tool-progress-list' },
    (spec.items || []).map((item) =>
      h('article', { key: item.name }, [
        h('div', [h('strong', item.name), h('em', `${item.progress}%`)]),
        h('p', `${item.owner || '负责人待定'} / ${item.status || '待确认'}`),
        h('span', [h('i', { style: { width: `${Math.max(4, Math.min(100, item.progress || 0))}%` } })]),
      ]),
    ),
  )
}

function renderDonutToolChart(spec) {
  return h(
    'div',
    { class: 'ai-tool-donut-list' },
    (spec.segments || []).map((item, index) =>
      h('article', { key: item.name }, [
        h(
          'div',
          {
            class: 'ai-tool-mini-donut',
            style: {
              '--donut-value': `${Math.max(0, Math.min(100, item.percent || item.value || 0))}%`,
              '--donut-color': toolSeriesColor(index),
            },
          },
          h('strong', `${item.percent || item.value}%`),
        ),
        h('div', [h('strong', item.name), h('span', `数量 ${item.value}`)]),
      ]),
    ),
  )
}

function toolLinePoints(values, maxValue) {
  if (!values.length) return ''
  return values
    .map((value, index) => {
      const x = toolLineX(index, values.length)
      const y = 176 - Math.max(0, Math.min(1, Number(value || 0) / maxValue)) * 150
      return `${x},${y}`
    })
    .join(' ')
}

function toolLineX(index, count) {
  if (count <= 1) return 42
  return 42 + (index / (count - 1)) * 458
}

function toolSeriesColor(index) {
  return ['#22c1b8', '#3b82f6', '#8b5cf6', '#f59e0b'][index % 4]
}

watch(activeKey, async (key) => {
  const epoch = ++navigationEpoch
  updateUrl(key)
  selectedMetricRaw.value = ''
  if (activeResearchContext.value && key !== activeResearchContext.value.module_key) {
    researchObjectExpanded.value = false
  }
  const category = moduleCategoryForKey(key)
  if (category) expandMenuGroup(category)
  const requests = []
  if (!pageCache.value[key]) requests.push(loadPageData(key))
  if (!operationTemplates.value[key]) requests.push(loadOperationTemplate(key))
  await Promise.all(requests)
  if (epoch !== navigationEpoch || key !== activeKey.value) return
  if (key === 'data-import') await loadDataUploads()
  if (epoch !== navigationEpoch || key !== activeKey.value) return
  await nextTick()
  if (workspaceRef.value) {
    workspaceRef.value.scrollTop = 0
  }
})

watch(currentPage, (page, oldPage) => {
  if (page && page.module?.key !== oldPage?.module?.key) {
    applyPageData(page)
  }
})

watch(materialSearchQuery, () => {
  if (!materialSearchOpen.value) return
  window.clearTimeout(materialSearchTimer)
  materialSearchTimer = window.setTimeout(runMaterialSearch, 260)
})

onMounted(async () => {
  window.addEventListener('keydown', handleMaterialSearchShortcut)
  window.addEventListener('popstate', handleHistoryNavigation)
  await initializeApp()
})

onBeforeUnmount(() => {
  window.removeEventListener('keydown', handleMaterialSearchShortcut)
  window.removeEventListener('popstate', handleHistoryNavigation)
  window.clearTimeout(materialSearchTimer)
})

async function initializeApp() {
  try {
    const response = await axios.get('/system/health')
    demoMode.value = response.data.data_source === 'explicit-demo-memory'
  } catch {
    // 登录请求会显示认证服务的实际状态。
  }
  await checkAuthSession()
}

function setAuthToken(token) {
  if (token) {
    axios.defaults.headers.common.Authorization = `Bearer ${token}`
  } else {
    delete axios.defaults.headers.common.Authorization
  }
}

async function checkAuthSession() {
  const token = localStorage.getItem(AUTH_TOKEN_KEY)
  if (!token) {
    authChecking.value = false
    return
  }

  authChecking.value = true
  try {
    setAuthToken(token)
    const response = await axios.get('/auth/session')
    currentUser.value = response.data.user
    activeResearchContext.value = demoMode.value ? readResearchContext() : null
    if (demoMode.value) await loadBootstrap()
  } catch {
    localStorage.removeItem(AUTH_TOKEN_KEY)
    setAuthToken('')
    currentUser.value = null
  } finally {
    authChecking.value = false
  }
}

async function submitLogin() {
  loginError.value = ''
  loginLoading.value = true
  try {
    const response = await axios.post('/auth/login', {
      username: loginForm.value.username,
      password: loginForm.value.password,
    })
    localStorage.setItem(AUTH_TOKEN_KEY, response.data.token)
    setAuthToken(response.data.token)
    currentUser.value = response.data.user
    activeResearchContext.value = demoMode.value ? readResearchContext() : null
    if (demoMode.value) await loadBootstrap()
    loginForm.value.password = ''
    ElMessage.success('登录成功')
  } catch (error) {
    localStorage.removeItem(AUTH_TOKEN_KEY)
    setAuthToken('')
    currentUser.value = null
    loginError.value = error?.response?.status === 401
      ? '账号或密码不正确，请检查后重试。'
      : '认证服务暂不可用，请确认后端已启动后重试。'
  } finally {
    loginLoading.value = false
    authChecking.value = false
  }
}

async function logout() {
  try {
    await axios.post('/auth/logout')
  } catch (error) {
    if (error.response?.status !== 401) {
      ElMessage.error('服务器暂未撤销会话，请重试退出登录。')
      return
    }
  }
  clearResearchContext()
  accountGeneration += 1
  materialSearchRequestId += 1
  navigationEpoch += 1
  window.clearTimeout(materialSearchTimer)
  pendingPageRequests.clear()
  localStorage.removeItem(AUTH_TOKEN_KEY)
  setAuthToken('')
  currentUser.value = null
  dataUploads.value = []
  selectedDataUploadId.value = ''
  dataUploadError.value = ''
  dataUploadLoading.value = false
  dataUploadUploading.value = false
  operationForms.value = {}
  activeOperation.value = {}
  operationPanelOpen.value = {}
  materialSearchQuery.value = ''
  materialSearchResponse.value = { query: '', scope: 'all', total: 0, facets: [], results: [], suggestions: [] }
  loadingPageKeys.value = new Set()
  pageLoadErrors.value = {}
  modules.value = []
  groups.value = []
  pageCache.value = {}
  operationTemplates.value = {}
  operationAiInputs.value = {}
  agentRun.value = null
  agentDrafts.value = []
  aiChartSpec.value = null
  hasAiInteraction.value = false
  aiDetailsOpen.value = false
  materialSearchOpen.value = false
  materialCompareSelection.value = []
  materialComparison.value = null
  materialCompareLoading.value = false
  ElMessage.info('已退出登录')
}

function normalizePreview(value = {}) {
  const data = value.data
  return {
    tool: value.tool || value.name || 'local-preview',
    answer: value.answer || value.message || '等待AI处理结果。',
    data: typeof data === 'string' ? data : JSON.stringify(data ?? {}, null, 2),
  }
}

function applyPageData(page) {
  chatInput.value = ''
  operationNotice.value = ''
  aiChartSpec.value = null
  aiResult.value = normalizePreview(page.ai_preview || page.workbench?.ai?.preview || defaultPreview)
  hasAiInteraction.value = false
  aiDetailsOpen.value = false
  agentRun.value = null
  agentDrafts.value = []
  agentNotice.value = ''
  confirmingDraftId.value = ''
}

async function loadBootstrap() {
  try {
    const response = await axios.get('/workspace/navigation')
    modules.value = response.data.modules
    groups.value = response.data.groups?.length ? response.data.groups : buildGroups(modules.value)
    if (!modules.value.some((item) => item.key === activeKey.value)) {
      activeKey.value = response.data.initial_key
    }
    await loadPageData(activeKey.value)
    await loadOperationTemplate(activeKey.value)
    if (activeKey.value === 'data-import') await loadDataUploads()
    if (activeResearchContext.value?.id) {
      await loadResearchObjectProfile(activeResearchContext.value.id)
    }
  } catch (error) {
    ElMessage.error(`后端初始化失败：${error.message}`)
  }
}

function dataUploadErrorMessage(error, fallback) {
  const detail = error?.response?.data?.detail
  if (typeof detail === 'string' && detail.trim()) return detail
  if (Array.isArray(detail)) return detail.map((item) => item.msg).join('；')
  return error?.message ? `${fallback}：${error.message}` : fallback
}

async function loadDataUploads() {
  const owner = accountGeneration
  dataUploadLoading.value = true
  dataUploadError.value = ''
  try {
    const response = await axios.get('/testing/data-uploads', {
      params: { module_key: 'data-import', limit: 30 },
    })
    if (owner !== accountGeneration) return
    dataUploads.value = response.data.uploads
    if (!dataUploads.value.some((item) => item.upload_id === selectedDataUploadId.value)) {
      selectedDataUploadId.value = dataUploads.value[0]?.upload_id || ''
    }
  } catch (error) {
    if (owner === accountGeneration) dataUploadError.value = dataUploadErrorMessage(error, '上传记录读取失败')
  } finally {
    if (owner === accountGeneration) dataUploadLoading.value = false
  }
}

async function uploadMaterialDataFile(payload) {
  const owner = accountGeneration
  if (dataUploadUploading.value) return
  dataUploadUploading.value = true
  dataUploadError.value = ''
  const body = new FormData()
  body.append('file', payload.file)
  body.append('material_object_id', payload.materialObjectId || '')
  body.append('sample_id', payload.sampleId || '')
  body.append('instrument', payload.instrument || '')
  body.append('data_type', payload.dataType || '通用测试数据')
  try {
    const response = await axios.post('/testing/data-uploads', body)
    if (owner !== accountGeneration) return
    const upload = response.data.upload
    dataUploads.value = [upload, ...dataUploads.value.filter((item) => item.upload_id !== upload.upload_id)]
    selectedDataUploadId.value = upload.upload_id
    ElMessage.success(`已保存并解析 ${upload.original_name}`)
  } catch (error) {
    if (owner === accountGeneration) dataUploadError.value = dataUploadErrorMessage(error, '文件上传失败')
  } finally {
    if (owner === accountGeneration) dataUploadUploading.value = false
  }
}

async function downloadMaterialDataFile(upload) {
  try {
    const response = await axios.get(`/testing/data-uploads/${upload.upload_id}/download`, { responseType: 'blob' })
    const url = URL.createObjectURL(response.data)
    const link = document.createElement('a')
    link.href = url
    link.download = upload.original_name || response.headers['content-disposition']?.split("UTF-8''")[1] || 'download'
    document.body.appendChild(link)
    link.click()
    link.remove()
    URL.revokeObjectURL(url)
  } catch (error) {
    ElMessage.error(dataUploadErrorMessage(error, '原文件下载失败'))
  }
}

async function removeMaterialDataFile(upload) {
  const owner = accountGeneration
  try {
    await ElMessageBox.confirm(`删除 ${upload.original_name} 及其持久化原文件？`, '删除上传记录', {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning',
    })
    if (owner !== accountGeneration) return
    await axios.delete(`/testing/data-uploads/${upload.upload_id}`)
    if (owner !== accountGeneration) return
    dataUploads.value = dataUploads.value.filter((item) => item.upload_id !== upload.upload_id)
    selectedDataUploadId.value = dataUploads.value[0]?.upload_id || ''
    ElMessage.success('上传记录及原文件已删除')
  } catch (error) {
    if (error === 'cancel' || error === 'close') return
    ElMessage.error(dataUploadErrorMessage(error, '上传记录删除失败'))
  }
}

function setPageLoading(key, loading) {
  const next = new Set(loadingPageKeys.value)
  if (loading) next.add(key)
  else next.delete(key)
  loadingPageKeys.value = next
}

function clearPageLoadError(key) {
  if (!pageLoadErrors.value[key]) return
  const next = { ...pageLoadErrors.value }
  delete next[key]
  pageLoadErrors.value = next
}

function loadPageData(key, { force = false } = {}) {
  if (!force && pageCache.value[key]) return Promise.resolve(pageCache.value[key])
  if (pendingPageRequests.has(key)) return pendingPageRequests.get(key)

  setPageLoading(key, true)
  clearPageLoadError(key)
  const request = axios.get(`/workspace/modules/${key}/page-data`)
    .then((response) => {
      pageCache.value = {
        ...pageCache.value,
        [key]: response.data,
      }
      if (key === activeKey.value) pageAnimationEpoch.value += 1
      return response.data
    })
    .catch((error) => {
      const message = error?.response?.status
        ? `页面数据请求失败（${error.response.status}）`
        : '页面数据连接失败，请检查服务状态。'
      pageLoadErrors.value = {
        ...pageLoadErrors.value,
        [key]: message,
      }
      if (key === activeKey.value) ElMessage.error(message)
      return null
    })
    .finally(() => {
      pendingPageRequests.delete(key)
      setPageLoading(key, false)
    })

  pendingPageRequests.set(key, request)
  return request
}

async function retryActivePage() {
  const key = activeKey.value
  await Promise.all([
    loadPageData(key, { force: true }),
    operationTemplates.value[key] ? Promise.resolve() : loadOperationTemplate(key),
  ])
}

async function loadOperationTemplate(key) {
  try {
    const response = await axios.get(`/workspace/modules/${key}/operation-template`)
    const template = response.data
    operationTemplates.value = {
      ...operationTemplates.value,
      [key]: template,
    }
    initOperationForm(key, template)
  } catch (error) {
    if (key === activeKey.value) {
      operationNotice.value = `业务办理模板加载失败：${error.message}`
    }
  }
}

function initOperationForm(key, template) {
  const existingByOperation = operationForms.value[key] || {}
  const legacyValues = Object.values(existingByOperation).some((value) => typeof value !== 'object') ? existingByOperation : {}
  const valuesByOperation = {}
  const operations = template.operations?.length ? template.operations : [{ key: 'create' }]
  for (const operation of operations) {
    const fields = operation.fields || template.fields || []
    const existing = existingByOperation[operation.key] || legacyValues
    const values = {}
    for (const field of fields) {
      values[field.key] = existing[field.key] ?? field.default ?? ''
    }
    valuesByOperation[operation.key] = values
  }
  operationForms.value = {
    ...operationForms.value,
    [key]: valuesByOperation,
  }
  if (!activeOperation.value[key]) {
    activeOperation.value = {
      ...activeOperation.value,
      [key]: template.operations?.[0]?.key || 'create',
    }
  }
}

function selectModule(key) {
  if (activeKey.value === key) {
    pageAnimationEpoch.value += 1
    if (workspaceRef.value) {
      workspaceRef.value.scrollTop = 0
    }
    return
  }
  activeKey.value = key
}

function handleHistoryNavigation() {
  const key = new URLSearchParams(window.location.search).get('page') || 'overview'
  if (key !== activeKey.value && modules.value.some((item) => item.key === key)) {
    activeKey.value = key
  }
}

function handleMaterialSearchShortcut(event) {
  if (!currentUser.value || (!event.ctrlKey && !event.metaKey) || event.key.toLowerCase() !== 'k') return
  event.preventDefault()
  openMaterialSearch()
}

function openMaterialSearch(requestedScope) {
  const scope = typeof requestedScope === 'string' ? requestedScope : pageResearchScope.value.key
  if (!materialSearchOpen.value) {
    materialSearchQuery.value = ''
    materialSearchScope.value = scope
  }
  materialSearchOpen.value = true
  runMaterialSearch()
}

function resolveResearchContextCompatibility(resolution = {}) {
  materialSearchQuery.value = resolution.suggestedQuery || ''
  materialSearchScope.value = resolution.resolveScope || pageResearchScope.value.key
  materialSearchOpen.value = true
  runMaterialSearch()
}

function focusMaterialSearch() {
  nextTick(() => materialSearchInputRef.value?.focus())
}

function setMaterialSearchScope(scope) {
  if (materialSearchScope.value === scope) return
  materialSearchScope.value = scope
  runMaterialSearch()
}

function applyMaterialSearchSuggestion(suggestion) {
  materialSearchQuery.value = suggestion
}

async function runMaterialSearch() {
  if (!currentUser.value) return
  const requestId = ++materialSearchRequestId
  materialSearchLoading.value = true
  try {
    const response = await axios.get('/research/materials/search', {
      params: {
        q: materialSearchQuery.value.trim(),
        scope: materialSearchScope.value,
        limit: 30,
      },
    })
    if (requestId !== materialSearchRequestId) return
    materialSearchResponse.value = response.data
  } catch (error) {
    if (requestId !== materialSearchRequestId) return
    materialSearchResponse.value = {
      ...materialSearchResponse.value,
      total: 0,
      results: [],
    }
    ElMessage.error(`材料研发索引读取失败：${error.message}`)
  } finally {
    if (requestId === materialSearchRequestId) materialSearchLoading.value = false
  }
}

function openMaterialSearchResult(result) {
  setResearchContext(result)
  materialComparison.value = null
  materialSearchOpen.value = false
  if (result.module_key && modules.value.some((item) => item.key === result.module_key)) {
    selectModule(result.module_key)
  }
}

function isMaterialCompareSelected(objectId) {
  return materialCompareSelection.value.some((item) => item.id === objectId)
}

function toggleMaterialCompare(result, checked) {
  if (!checked) {
    materialCompareSelection.value = materialCompareSelection.value.filter((item) => item.id !== result.id)
    return
  }
  if (isMaterialCompareSelected(result.id)) return
  if (materialCompareSelection.value.length >= 4) {
    ElMessage.warning('一次最多对比4个研发对象')
    return
  }
  materialCompareSelection.value = [...materialCompareSelection.value, result]
}

function clearMaterialCompareSelection() {
  materialCompareSelection.value = []
}

async function runMaterialComparison() {
  materialCompareLoading.value = true
  try {
    const response = await axios.post('/research/material-objects/compare', {
      object_ids: materialCompareSelection.value.map((item) => item.id),
    })
    materialComparison.value = response.data
    materialSearchOpen.value = false
    if (workspaceRef.value) workspaceRef.value.scrollTop = 0
  } catch (error) {
    ElMessage.error(`研发对象对比失败：${error.message}`)
  } finally {
    materialCompareLoading.value = false
  }
}

function selectComparisonObject(entity) {
  setResearchContext(entity)
  materialComparison.value = null
  if (entity.module_key && modules.value.some((item) => item.key === entity.module_key)) {
    selectModule(entity.module_key)
  }
}

function readResearchContext() {
  try {
    const stored = JSON.parse(window.sessionStorage.getItem(RESEARCH_CONTEXT_KEY + ':' + currentUser.value?.username) || 'null')
    return stored?.title && stored?.entity_type ? stored : null
  } catch {
    return null
  }
}

function setResearchContext(result) {
  activeResearchContext.value = {
    id: result.id,
    entity_type: result.entity_type,
    type_label: result.type_label,
    title: result.title,
    family: result.family,
    stage: result.stage,
    status: result.status,
    description: result.description,
    metrics: result.metrics || [],
    module_key: result.module_key,
    project_id: result.project_id,
  }
  researchObjectExpanded.value = true
  try {
    window.sessionStorage.setItem(RESEARCH_CONTEXT_KEY + ':' + currentUser.value?.username, JSON.stringify({
      id: result.id, entity_type: result.entity_type, title: result.title,
    }))
  } catch {
    // The selected object remains active until the page is reloaded.
  }
  loadResearchObjectProfile(result.id)
}

function clearResearchContext() {
  researchProfileRequestId += 1
  activeResearchContext.value = null
  researchObjectExpanded.value = false
  researchObjectProfile.value = null
  researchProfileLoading.value = false
  try {
    window.sessionStorage.removeItem(RESEARCH_CONTEXT_KEY + ':' + currentUser.value?.username)
  } catch {
    // Session storage is optional.
  }
}

function toggleResearchObjectWorkspace() {
  researchObjectExpanded.value = !researchObjectExpanded.value
}

async function loadResearchObjectProfile(objectId) {
  const requestId = ++researchProfileRequestId
  researchProfileLoading.value = true
  researchObjectProfile.value = null
  try {
    const response = await axios.get(`/research/material-objects/${encodeURIComponent(objectId)}/profile`)
    if (requestId !== researchProfileRequestId) return
    researchObjectProfile.value = response.data
  } catch (error) {
    if (requestId !== researchProfileRequestId) return
    ElMessage.error(`研发对象谱系读取失败：${error.message}`)
  } finally {
    if (requestId === researchProfileRequestId) researchProfileLoading.value = false
  }
}

function handleResearchAction(action) {
  const targetKey = action?.module_key
  const operationKey = action?.operation_key
  if (!targetKey || !operationKey || !modules.value.some((item) => item.key === targetKey)) return

  activeOperation.value = {
    ...activeOperation.value,
    [targetKey]: operationKey,
  }
  operationPanelOpen.value = {
    ...operationPanelOpen.value,
    [targetKey]: true,
  }
  operationAiInputs.value = {
    ...operationAiInputs.value,
    [targetKey]: {
      ...(operationAiInputs.value[targetKey] || {}),
      [operationKey]: action.instruction || '',
    },
  }
  operationNotice.value = ''
  selectModule(targetKey)
  ElMessage.info(`已进入${action.label}，可直接AI填写或人工补充。`)
}

function materialSearchResultIcon(entityType) {
  return {
    material: Collection,
    formula: SetUp,
    project: Operation,
    sample: Files,
    batch: Notebook,
    characterization: Histogram,
    test: DataAnalysis,
  }[entityType] || Search
}

function updateUrl(key) {
  const url = new URL(window.location.href)
  url.searchParams.set('page', key)
  window.history.replaceState({}, '', `${url.pathname}${url.search}`)
}

function buildGroups(list) {
  const grouped = new Map()
  for (const item of list) {
    if (!grouped.has(item.category)) grouped.set(item.category, { category: item.category, items: [] })
    grouped.get(item.category).items.push(item)
  }
  return [...grouped.values()]
}

function moduleCategoryForKey(key) {
  return modules.value.find((item) => item.key === key)?.category || ''
}

function isMenuGroupCollapsed(category) {
  return collapsedMenuGroups.value.has(category)
}

function toggleMenuGroup(category) {
  const next = new Set(collapsedMenuGroups.value)
  if (next.has(category)) {
    next.delete(category)
  } else {
    next.add(category)
  }
  collapsedMenuGroups.value = next
}

function expandMenuGroup(category) {
  if (!collapsedMenuGroups.value.has(category)) return
  const next = new Set(collapsedMenuGroups.value)
  next.delete(category)
  collapsedMenuGroups.value = next
}

function operationFormValues() {
  return operationForms.value[activeKey.value]?.[activeOperationKey.value] || {}
}

function operationFieldValue(key) {
  return operationFormValues()[key] ?? ''
}

function updateOperationField(key, value) {
  operationForms.value = {
    ...operationForms.value,
    [activeKey.value]: {
      ...(operationForms.value[activeKey.value] || {}),
      [activeOperationKey.value]: {
        ...operationFormValues(),
        [key]: value,
      },
    },
  }
}

function setActiveOperation(key) {
  if (activeOperationKey.value === key) return
  activeOperation.value = {
    ...activeOperation.value,
    [activeKey.value]: key,
  }
  operationNotice.value = ''
}

function handleOperationTabKeydown(event, currentIndex) {
  const operations = operationTemplate.value?.operations || []
  if (!operations.length) return
  let nextIndex = currentIndex
  if (event.key === 'ArrowRight') nextIndex = (currentIndex + 1) % operations.length
  else if (event.key === 'ArrowLeft') nextIndex = (currentIndex - 1 + operations.length) % operations.length
  else if (event.key === 'Home') nextIndex = 0
  else if (event.key === 'End') nextIndex = operations.length - 1
  else return

  event.preventDefault()
  const nextOperation = operations[nextIndex]
  setActiveOperation(nextOperation.key)
  nextTick(() => document.getElementById(`operation-tab-${nextOperation.key}`)?.focus())
}

function operationTabStatus(operation) {
  const recordCount = operationRecords.value.filter((record) => record.operation_type === operation.key).length
  if (recordCount) return { kind: 'recorded', label: `${recordCount}条记录` }

  const values = operationForms.value[activeKey.value]?.[operation.key] || {}
  const hasDraft = (operation.fields || []).some((field) => {
    const value = String(values[field.key] ?? '').trim()
    const defaultValue = String(field.default ?? '').trim()
    return value && value !== defaultValue
  })
  return hasDraft ? { kind: 'draft', label: '草稿' } : { kind: 'empty', label: '待填写' }
}

function isOperationPanelOpen() {
  return Boolean(operationPanelOpen.value[activeKey.value])
}

function toggleOperationPanel() {
  operationPanelOpen.value = {
    ...operationPanelOpen.value,
    [activeKey.value]: !isOperationPanelOpen(),
  }
}

function applyOperationHint(hint) {
  operationAiInput.value = hint
}

function activeOperationLabel(key) {
  return operationTemplate.value?.operations?.find((item) => item.key === key)?.label || key || '材料研发办理'
}

function operationTypeLabel(key) {
  return operationTemplate.value?.operations?.find((item) => item.key === key)?.label || key || '材料研发记录'
}

function operationRecordSummary(record) {
  const values = record.values || {}
  return (
    values.project_name ||
    values.material_name ||
    values.experiment_goal ||
    values.sample_code ||
    values.resource_name ||
    values.request_name ||
    values.topic_name ||
    values.batch_name ||
    values.training_name ||
    values.evidence_title ||
    values.equipment ||
    values.parameter_name ||
    values.task_package ||
    values.audit_object ||
    values.report_type ||
    values.objective ||
    record.operation_type
  )
}

function renderOperationField(field) {
  const label = h('span', [field.label, field.required ? h('i', '*') : null])
  const value = operationFieldValue(field.key)
  const className = ['operation-field', field.type === 'textarea' ? 'operation-field-wide' : '']
  if (field.type === 'textarea') {
    return h('label', { class: className, key: field.key }, [
      label,
      h('textarea', {
        value,
        placeholder: field.placeholder,
        onInput: (event) => updateOperationField(field.key, event.target.value),
      }),
    ])
  }
  if (field.type === 'select') {
    const options = field.options || []
    const visibleOptions = value && !options.includes(value) ? [value, ...options] : options
    return h('label', { class: className, key: field.key }, [
      label,
      h(
        'select',
        {
          value,
          onChange: (event) => updateOperationField(field.key, event.target.value),
        },
        [
          h('option', { value: '' }, '请选择'),
          ...visibleOptions.map((option) => h('option', { key: option, value: option }, option)),
        ],
      ),
    ])
  }
  return h('label', { class: className, key: field.key }, [
    label,
    h('input', {
      type: field.type === 'number' || field.type === 'date' ? field.type : 'text',
      value,
      placeholder: field.placeholder,
      onInput: (event) => updateOperationField(field.key, event.target.value),
    }),
  ])
}

async function aiFillOperation() {
  const template = operationTemplate.value
  if (!template) return
  const instruction = operationAiInput.value.trim() || operationAiPlaceholder.value
  operationLoading.value = true
  operationNotice.value = ''
  try {
    const response = await axios.post(`/workspace/modules/${activeKey.value}/operations/ai-fill`, {
      operation_type: activeOperationKey.value,
      instruction,
      current_values: operationFormValues(),
      context: agentContext(),
    })
    operationForms.value = {
      ...operationForms.value,
      [activeKey.value]: {
        ...(operationForms.value[activeKey.value] || {}),
        [activeOperationKey.value]: {
          ...operationFormValues(),
          ...(response.data.values || {}),
        },
      },
    }
    operationNotice.value = response.data.message || 'AI已补齐材料研发字段。'
    ElMessage.success('AI已补齐材料研发字段')
  } catch (error) {
    operationNotice.value = `AI智能填写失败：${error.message}`
  } finally {
    operationLoading.value = false
  }
}

async function submitOperation() {
  const template = operationTemplate.value
  if (!template) return
  const values = operationFormValues()
  const missing = activeOperationFields.value.filter((field) => field.required && !String(values[field.key] ?? '').trim())
  if (missing.length) {
    ElMessage.warning(`请先填写：${missing.map((field) => field.label).join('、')}`)
    return
  }
  operationSaving.value = true
  operationNotice.value = ''
  try {
    const response = await axios.post(`/workspace/modules/${activeKey.value}/operations`, {
      operation_type: activeOperationKey.value,
      values,
      ai_generated: Boolean(operationAiInput.value.trim()),
      context: {
        research_object: activeResearchContext.value,
      },
    })
    appendOperationRecordToPageCache(response.data.record)
    operationNotice.value = response.data.message || '材料研发记录已保存。'
    ElMessage.success('材料研发记录已保存')
  } catch (error) {
    operationNotice.value = `材料研发记录保存失败：${error.message}`
  } finally {
    operationSaving.value = false
  }
}

function appendOperationRecordToPageCache(record) {
  const key = record.module_key || activeKey.value
  const page = pageCache.value[key]
  if (!page) return
  const operation_records = [record, ...(page.operation_records || [])].slice(0, 8)
  pageCache.value = {
    ...pageCache.value,
    [key]: {
      ...page,
      operation_records,
    },
  }
}

function applyHint(hint) {
  chatInput.value = hint
}

async function runAiHint(hint) {
  if (!hint || aiLoading.value) return
  chatInput.value = hint
  await sendAi({ forceAgent: true })
}

function applyDefaultPrompt() {
  chatInput.value = aiPrompt.value || instructionPlaceholder.value
}

async function analyzeWorkflowStage(stage) {
  if (aiLoading.value) return
  const researchObject = activeResearchContext.value
    ? `当前研发对象为${activeResearchContext.value.title}（${activeResearchContext.value.id}，${activeResearchContext.value.stage}）`
    : '当前尚未绑定单一研发对象，请基于页面项目组合与材料证据进行研判'
  chatInput.value = [
    `请对${activeModule.value.title}的“${stage.phase}”环节进行AI研判。`,
    researchObject,
    `研发主链：${stage.stages.map((item) => item.phase).join(' → ')}。`,
    `结合页面指标${activeModule.value.metrics.join('、')}，输出目标达成度、证据完整度、主要风险、建议动作及对上下游环节的影响。`,
  ].join('')
  await sendAi()
}

async function analyzeMaterialRelationship(relationship) {
  if (!relationship || aiLoading.value) return
  const currentObject = activeResearchContext.value
  const objectText = currentObject
    ? `${currentObject.title}（${currentObject.id}）`
    : activeModule.value.title
  chatInput.value = [
    `请对${objectText}的“${relationship.label}”执行材料五元关联研判。`,
    `当前值：${relationship.value}；状态：${relationship.status}；关联覆盖：${relationship.coverage}%。`,
    `来源记录：${relationship.source_title}（${relationship.source_id}）；证据编号：${relationship.evidence_ids?.join('、') || '待补齐'}。`,
    `当前关联解释：${relationship.relation}`,
    '请给出上游约束、下游影响、证据缺口和可执行验证动作，并判断是否影响项目阶段门或中试放行。',
  ].join('')
  await sendAi({ forceAgent: true })
}

async function analyzeStageGate(gate) {
  if (!gate || aiLoading.value) return
  const currentObject = activeResearchContext.value
  const objectText = currentObject
    ? `${currentObject.title}（${currentObject.id}）`
    : activeModule.value.title
  const criteria = (gate.criteria || [])
    .map((item) => `${item.label}${item.coverage}%/门槛${item.threshold}%（${item.status}）`)
    .join('；')
  chatInput.value = [
    `请对${objectText}执行材料阶段门准入研判。`,
    `当前门禁：${gate.gate}；研发阶段：${gate.stage}；就绪度：${gate.score}分；系统结论：${gate.verdict}。`,
    `五元准入条件：${criteria}。`,
    `未决项：${gate.blocking_items?.join('；') || '无'}。`,
    `请核验是否可以进入${gate.next_stage}，输出放行结论、附带条件、阻断证据、责任人与关闭期限。`,
  ].join('')
  await sendAi({ forceAgent: true })
}

async function analyzeProjectPortfolio(project) {
  if (!project || aiLoading.value) return
  const mode = project.portfolioMode || {}
  chatInput.value = [
    `请对新材料研发项目“${project.label}”（${project.objectId}）执行材料项目组合研判。`,
    `当前评价视角：${mode.label || '技术价值'}；TRL ${project.trl}，MRL ${project.mrl}，证据完备度${project.evidenceReadiness}%，阶段门${project.gateScore}分。`,
    `商业价值${project.commercial}，风险敞口${project.risk}，资源投入${project.resource}%，当前状态${project.status}，下一门禁${project.nextGate}。`,
    `现有证据：${project.evidence}`,
    '请直接给出加速推进、条件推进、补证观察或退出整合结论，并说明成熟度差距、证据缺口、资源调整和下一阶段门动作。',
  ].join('')
  await sendAi({
    forceAgent: true,
    context: {
      project_decision: {
        object_id: project.objectId,
        title: project.label,
        family: project.family,
        status: project.status,
        trl: project.trl,
        mrl: project.mrl,
        commercial: project.commercial,
        evidence_readiness: project.evidenceReadiness,
        gate_score: project.gateScore,
        next_gate: project.nextGate,
        risk: project.risk,
        resource: project.resource,
        confidence: project.confidence,
        detail: project.detail,
        evidence: project.evidence,
        mode: mode.label || '技术价值',
      },
    },
  })
}

async function analyzeMaterialInitiation(candidate) {
  if (!candidate || aiLoading.value) return
  const requirements = (candidate.requirements || [])
    .map((item) => `${item.label}${item.current}${item.unit}/${item.direction === 'min' ? '≥' : '≤'}${item.target}${item.unit}（${item.met ? '达标' : item.status}）`)
    .join('；')
  const criteria = (candidate.criteria || [])
    .map((item) => `${item.label}${item.score}分（${item.status}）`)
    .join('；')
  const route = candidate.selectedRoute || {}
  chatInput.value = [
    `请对候选课题“${candidate.label}”（${candidate.proposalId}）执行新材料立项智能研判。`,
    `材料体系${candidate.materialTitle}（${candidate.materialId}），应用场景${candidate.application}，需求发起方${candidate.sponsor}。`,
    `关键技术门槛：${requirements}。当前建议路线${route.label || '待选择'}，综合${route.score || 0}分，主要风险${route.risk || '待识别'}。`,
    `准入评审：${criteria}。现有结论${candidate.value}，证据状态${candidate.evidenceStatus}，目标门禁${candidate.targetGate}。`,
    `前置条件：${candidate.conditions?.join('；') || '无'}。请直接给出建议立项、条件立项或暂缓补证，并列出未达标指标、路线边界、补证动作和项目创建条件。`,
  ].join('')
  await sendAi({
    forceAgent: true,
    context: {
      initiation_decision: {
        proposal_id: candidate.proposalId,
        title: candidate.label,
        family: candidate.family,
        application: candidate.application,
        sponsor: candidate.sponsor,
        material_id: candidate.materialId,
        material_title: candidate.materialTitle,
        owner: candidate.owner,
        due: candidate.due,
        score: candidate.score,
        confidence: candidate.confidence,
        current_decision: candidate.value,
        current_status: candidate.status,
        target_gate: candidate.targetGate,
        cycle: candidate.cycle,
        budget: candidate.budget,
        evidence_id: candidate.evidenceId,
        evidence_status: candidate.evidenceStatus,
        evidence: candidate.evidence,
        selected_route: route,
        requirements: candidate.requirements || [],
        criteria: candidate.criteria || [],
        conditions: candidate.conditions || [],
      },
    },
  })
}

async function analyzeMaterialTaskDispatch(task) {
  if (!task || aiLoading.value) return
  const dependencies = (task.dependencies || []).map((item) => `${item.label}（${item.status}）`).join('；')
  const downstream = (task.downstream || []).map((item) => `${item.label}（${item.status}）`).join('；')
  const blockerActions = (task.blocker?.actions || [])
    .map((item) => `${item.label}（${item.owner}，${item.completed ? '已完成' : item.status}，${item.due}）`)
    .join('；')
  chatInput.value = [
    `请对材料研发任务“${task.label}”（${task.taskId}）执行材料研发任务调度研判。`,
    `关联项目${task.projectTitle}（${task.projectId}），材料体系${task.materialTitle}（${task.materialId}），当前环节${task.effectiveLane}，进度${task.effectiveProgress}%，优先级${task.effectivePriority}。`,
    `前置依赖：${dependencies}。下游交付：${downstream}。`,
    `资源${task.resource.label}（${task.resource.code}）负载${task.resource.load}%，时隙${task.resource.slot}，等待${task.resource.wait}。`,
    `交付物${task.deliverable}；验收口径${task.acceptance}；当前结果${task.actual}；证据${task.evidenceId}状态${task.evidenceStatus}。`,
    task.blocker ? `阻塞${task.blocker.type}：${task.blocker.reason}；影响${task.blocker.impact}；关闭进度${task.blockerProgress}%；动作${blockerActions}。` : '当前无登记阻塞。',
    '请直接给出阻塞重排、资源插队、条件推进、保持排程或验收关闭，并说明依赖影响、资源动作、责任人、期限和证据交接要求。',
  ].join('')
  await sendAi({
    forceAgent: true,
    context: {
      task_dispatch: {
        task_id: task.taskId,
        title: task.label,
        phase: task.phase,
        family: task.family,
        project_id: task.projectId,
        project_title: task.projectTitle,
        material_id: task.materialId,
        material_title: task.materialTitle,
        owner: task.owner,
        team: task.team,
        due: task.due,
        lane: task.effectiveLane,
        progress: task.effectiveProgress,
        priority: task.effectivePriority,
        dependencies: task.dependencies || [],
        downstream: task.downstream || [],
        resource: task.resource || {},
        deliverable: task.deliverable,
        acceptance: task.acceptance,
        actual: task.actual,
        evidence_id: task.evidenceId,
        evidence_status: task.evidenceStatus,
        handoff: task.handoff || {},
        blocked: task.blocked,
        blocker_progress: task.blockerProgress,
        blocker: task.blocker,
      },
    },
  })
}

async function analyzeMaterialAiWorkspace(payload) {
  if (!payload?.context || !payload?.intent || !payload?.decision || aiLoading.value) return
  const { context, intent, decision } = payload
  const signals = (context.signals || [])
    .map((item) => `${item.label}${item.value}（目标${item.limit}，${item.status}）`)
    .join('；')
  chatInput.value = [
    `请对材料研发对象“${context.title}”（${context.code}）执行材料研发协同研判。`,
    `关联项目${context.project}，材料体系${context.family}，当前阶段${context.stage}，责任人${context.owner}。`,
    `目标${context.target}；关键指标：${signals}。`,
    `证据${context.evidence}状态${context.evidenceStatus}，成熟度${context.readiness}%。`,
    `当前任务为${intent.label}，页面直接预判为“${decision.verdict}”：${decision.summary}`,
    `请复核该结论，输出关键发现、风险边界、下一动作和${intent.moduleLabel}写回内容。`,
  ].join('')
  await sendAi({
    forceAgent: true,
    context: {
      material_ai_workspace: {
        object_code: context.code,
        title: context.title,
        project_id: context.project,
        family: context.family,
        stage: context.stage,
        owner: context.owner,
        target: context.target,
        readiness: context.readiness,
        evidence_id: context.evidence,
        evidence_status: context.evidenceStatus,
        signals: context.signals || [],
        intent_key: intent.key,
        intent_label: intent.label,
        tools: intent.tools || [],
        direct_decision: decision,
        instruction: payload.instruction,
        writeback_target: intent.moduleKey,
        writeback_label: intent.moduleLabel,
        writeback_drafted: payload.writebackDrafted,
      },
    },
  })
}

async function analyzeMaterialBudget(project) {
  if (!project || aiLoading.value) return
  const selectedSaving = project.selectedSaving || {}
  const drivers = (project.drivers || [])
    .map((item) => `${item.label}（影响${item.impact}万，${item.status}）`)
    .join('；')
  const gateRequirements = (project.gate?.requirements || [])
    .map((item) => `${item.label}（${item.met ? '满足' : item.status}）`)
    .join('；')
  chatInput.value = [
    `请对新材料研发项目“${project.label}”（${project.objectId}）执行材料研发资金智能研判。`,
    `材料体系${project.materialTitle}（${project.materialId}），当前阶段${project.stage}，下一门禁${project.nextGate}。`,
    `预算${project.planned}万，已支付${project.spent}万，已承诺${project.committed}万，资金占用${project.occupied}万，原完工预测${project.forecast}万，当前有效预测${project.effectiveForecast}万。`,
    `费用驱动：${drivers}。阶段门就绪${project.gate?.readiness || 0}%/门槛${project.gate?.threshold || 0}%，要求：${gateRequirements}。`,
    `证据${project.evidenceId}状态${project.evidenceStatus}。降本方案${selectedSaving.label || '未选择'}，预计节省${selectedSaving.amount || 0}万，${project.savingAdopted ? '已纳入资金基线' : '尚未采用'}。`,
    '请直接给出按计划拨款、条件拨款、冻结并纠偏、预算重排或执行降本方案，并说明资金偏差、阶段门证据、拨款动作、降本边界和回写要求。',
  ].join('')
  await sendAi({
    forceAgent: true,
    context: {
      budget_decision: {
        budget_id: project.budgetId,
        project_id: project.objectId,
        project_title: project.projectTitle,
        title: project.label,
        family: project.family,
        material_id: project.materialId,
        material_title: project.materialTitle,
        stage: project.stage,
        next_gate: project.nextGate,
        owner: project.owner,
        due: project.due,
        planned: project.planned,
        spent: project.spent,
        committed: project.committed,
        occupied: project.occupied,
        forecast: project.forecast,
        effective_forecast: project.effectiveForecast,
        variance: project.variance,
        execution: project.execution,
        confidence: project.confidence,
        evidence_readiness: project.evidenceReadiness,
        evidence_id: project.evidenceId,
        evidence_status: project.evidenceStatus,
        evidence: project.evidence,
        gate: project.gate || {},
        gate_ready: project.gateReady,
        gate_requested: project.gateRequested,
        categories: project.categories || [],
        drivers: project.drivers || [],
        selected_saving: selectedSaving,
        saving_adopted: project.savingAdopted,
      },
    },
  })
}

async function analyzeMilestoneDeviation(payload) {
  if (!payload?.project || !payload?.task || aiLoading.value) return
  const { project, task } = payload
  chatInput.value = [
    `请对新材料研发项目“${project.label}”（${project.objectId}）的“${task.phase}”执行材料里程碑偏差研判。`,
    `节点编号${task.code}，计划第${task.start}至${task.end}天，当前完成${task.progress}%，计划裕量${task.slack}天，风险状态${task.risk}。`,
    `交付物：${task.deliverable}；验收口径：${task.acceptance}；当前结果：${task.actual}。`,
    `证据状态${task.evidenceStatus}，证据编号${task.evidenceId}；项目下一门禁为${project.nextGate}。`,
    '请直接判断按期放行、条件推进或阻塞纠偏，并给出证据缺口、责任动作、关闭期限和对下一门禁的影响。',
  ].join('')
  await sendAi({
    forceAgent: true,
    context: {
      milestone_decision: {
        project_id: project.objectId,
        project_title: project.label,
        family: project.family,
        target: project.target,
        next_gate: project.nextGate,
        phase: task.phase,
        code: task.code,
        owner: task.owner,
        start: task.start,
        end: task.end,
        progress: task.progress,
        slack: task.slack,
        risk: task.risk,
        deliverable: task.deliverable,
        acceptance: task.acceptance,
        actual: task.actual,
        evidence_status: task.evidenceStatus,
        evidence_id: task.evidenceId,
      },
    },
  })
}

async function analyzeMaterialRiskClosure(risk) {
  if (!risk || aiLoading.value) return
  const controls = (risk.controls || [])
    .map((control) => `${control.label}（${control.owner}，${control.completed ? '已完成' : control.status}，${control.due}）`)
    .join('；')
  chatInput.value = [
    `请对新材料研发风险“${risk.label}”（${risk.riskId}）执行材料研发风险关闭研判。`,
    `关联项目${risk.projectTitle}（${risk.objectId}），材料体系${risk.materialTitle}（${risk.materialId}），当前阶段${risk.stage}，下一门禁${risk.nextGate}。`,
    `风险等级${risk.status}，概率P${risk.probability}、影响I${risk.impact}、风险分${risk.score}，当前关闭进度${risk.closureProgress}%。`,
    `监测信号${risk.signal.label}当前${risk.signal.actual}${risk.signal.unit}，关闭阈值${risk.signal.direction === 'min' ? '≥' : '≤'}${risk.signal.threshold}${risk.signal.unit}。`,
    `根因：${risk.cause}；关闭标准：${risk.closureCriteria}；证据${risk.evidenceId}状态${risk.evidenceStatus}。`,
    `处置动作：${controls}。请直接判断可以关闭、条件关闭或继续阻塞，并给出剩余证据、责任动作、关闭期限和对${risk.nextGate}的影响。`,
  ].join('')
  await sendAi({
    forceAgent: true,
    context: {
      risk_decision: {
        risk_id: risk.riskId,
        title: risk.label,
        risk_type: risk.riskType,
        status: risk.status,
        probability: risk.probability,
        impact: risk.impact,
        score: risk.score,
        closure_progress: risk.closureProgress,
        project_id: risk.objectId,
        project_title: risk.projectTitle,
        material_id: risk.materialId,
        material_title: risk.materialTitle,
        family: risk.family,
        stage: risk.stage,
        next_gate: risk.nextGate,
        owner: risk.owner,
        due: risk.due,
        signal_label: risk.signal.label,
        signal_actual: risk.signal.actual,
        signal_threshold: risk.signal.threshold,
        signal_unit: risk.signal.unit,
        signal_direction: risk.signal.direction,
        cause: risk.cause,
        closure_criteria: risk.closureCriteria,
        evidence_id: risk.evidenceId,
        evidence_status: risk.evidenceStatus,
        controls: risk.controls,
      },
    },
  })
}

function buildAgentInstruction() {
  const visibleInstruction = chatInput.value.trim()
  if (visibleInstruction) return visibleInstruction
  if (materialComparison.value) {
    const titles = materialComparison.value.objects.map((item) => item.object.title).join('、')
    return `请分析${titles}的当前对比结果，说明各自优势、证据缺口、风险和下一步验证建议。`
  }
  if (activeResearchContext.value) {
    return `请围绕${activeResearchContext.value.title}分析当前页面数据，并生成下一步新材料研发建议。`
  }
  return aiPrompt.value || '请分析当前页面数据，并生成下一步新材料研发建议。'
}

function agentContext() {
  const researchProfile = researchObjectProfile.value
  const comparison = materialComparison.value
  return {
    page: activeModule.value.title,
    module_key: activeModule.value.key,
    category: activeModule.value.category,
    focus: activeModule.value.focus,
    metrics: activeModule.value.metrics,
    research_object: activeResearchContext.value,
    research_profile: researchProfile
      ? {
          summary: researchProfile.summary,
          relationships: researchProfile.relationships,
          gate_readiness: researchProfile.gate_readiness,
          properties: researchProfile.properties?.slice(0, 6),
          evidence: researchProfile.evidence?.slice(0, 6).map((item) => ({
            id: item.id,
            type_label: item.type_label,
            title: item.title,
            status: item.status,
            evidence_level: item.evidence_level,
          })),
          decision: researchProfile.decision,
        }
      : null,
    material_comparison: comparison
      ? {
          dimensions: comparison.dimensions,
          objects: comparison.objects,
          property_matrix: comparison.property_matrix,
          recommendation: comparison.recommendation,
        }
      : null,
    workbench: {
      fields: workbench.value.fields,
      records: workbench.value.records,
      overviewOps: workbench.value.overviewOps,
    },
    visual: {
      type: visualModel.value.type,
      layout: visualModel.value.layout,
      mainKind: visualModel.value.mainKind,
      title: visualModel.value.title,
    },
    intelligent_workflow: {
      label: pageWorkflow.value.label,
      active_stage: {
        phase: pageWorkflow.value.activeStage.phase,
        label: pageWorkflow.value.activeStage.label,
        key: pageWorkflow.value.activeStage.key,
      },
      stages: pageWorkflow.value.stages.map((stage) => ({
        phase: stage.phase,
        label: stage.label,
        key: stage.key,
      })),
    },
  }
}

async function sendAi(options = {}) {
  const instruction = buildAgentInstruction()
  hasAiInteraction.value = true
  aiDetailsOpen.value = false
  aiLoading.value = true
  agentNotice.value = ''
  aiChartSpec.value = null
  if (!isWorkbenchPage.value) {
    await focusAiResult()
  }
  try {
    if (options?.forceAgent !== true && shouldUseRegisteredTools(instruction)) {
      await runRegisteredAiTools(instruction)
      return
    }
    const response = await axios.post('/assistant/runs', {
      module_key: activeModule.value.key,
      instruction,
      context: {
        ...agentContext(),
        ...(options.context || {}),
      },
    })
    agentRun.value = response.data
    agentDrafts.value = response.data.drafts || []
    aiResult.value = normalizePreview({
      tool: response.data.tool_calls?.[0]?.name || `local-${response.data.intent}`,
      answer: response.data.answer,
      data: formatAgentData(response.data),
    })
    agentNotice.value = `已生成 ${agentDrafts.value.length} 条Agent草稿，确认后写入业务页面记录。`
  } catch (error) {
    await fallbackAi(instruction, error)
  } finally {
    aiLoading.value = false
    if (!isWorkbenchPage.value) {
      await focusAiResult()
    }
  }
}

async function focusAiResult() {
  await nextTick()
  aiResultRef.value?.scrollIntoView?.()
}

function shouldUseRegisteredTools(instruction) {
  return /图|趋势|走势|进度|甘特|里程碑|对比|比较|分布|统计|柱状|折线|饼图|环图|曲线/.test(instruction)
}

async function runRegisteredAiTools(instruction) {
  const response = await axios.post('/assistant/tools/run', {
    module_key: activeModule.value.key,
    instruction,
    context: agentContext(),
  })
  agentRun.value = response.data
  agentDrafts.value = []
  aiChartSpec.value = response.data.chart_spec || null
  aiResult.value = normalizePreview({
    tool: response.data.selected_tool || response.data.tool_calls?.[1]?.name || 'registered-ai-tools',
    answer: response.data.answer,
    data: formatAiToolData(response.data),
  })
  agentNotice.value = response.data.message || 'AI已调用注册工具并生成图表结果。'
}

async function fallbackAi(instruction, originalError) {
  try {
    const response = await axios.post('/assistant/chat', { message: instruction })
    aiResult.value = normalizePreview({
      tool: 'remote-ai-chat',
      answer: response.data.answer,
      data: response.data.data || response.data,
    })
    agentNotice.value = 'Agent草稿接口不可用，已返回普通AI对话结果。'
  } catch (fallbackError) {
    agentNotice.value = `AI处理失败：${originalError?.message || fallbackError.message}`
  }
}

async function confirmAgentDraft(draft) {
  confirmingDraftId.value = draft.draft_id
  try {
    const response = await axios.post(`/assistant/drafts/${draft.draft_id}/confirm`)
    updateAgentDraft(response.data.draft)
    appendConfirmedToPageCache(response.data.draft)
    agentNotice.value = response.data.message || '草稿已确认并写入业务页面记录。'
    aiResult.value = {
      ...aiResult.value,
      answer: agentNotice.value,
    }
  } catch (error) {
    agentNotice.value = `草稿写入失败：${error.message}`
  } finally {
    confirmingDraftId.value = ''
  }
}

async function discardAgentDraft(draft) {
  try {
    const response = await axios.post(`/assistant/drafts/${draft.draft_id}/discard`)
    updateAgentDraft(response.data.draft)
    agentNotice.value = response.data.message || '草稿已放弃，未写入业务页面记录。'
  } catch (error) {
    agentNotice.value = `草稿放弃失败：${error.message}`
  }
}

function updateAgentDraft(nextDraft) {
  agentDrafts.value = agentDrafts.value.map((draft) => (draft.draft_id === nextDraft.draft_id ? nextDraft : draft))
  if (agentRun.value?.drafts) {
    agentRun.value = {
      ...agentRun.value,
      drafts: agentRun.value.drafts.map((draft) => (draft.draft_id === nextDraft.draft_id ? nextDraft : draft)),
    }
  }
}

function appendConfirmedToPageCache(draft) {
  const key = draft.module_key || activeKey.value
  const page = pageCache.value[key]
  if (!page) return
  const agent_confirmed = [...(page.agent_confirmed || []), draft].slice(-12)
  pageCache.value = {
    ...pageCache.value,
    [key]: {
      ...page,
      agent_confirmed,
    },
  }
}

function formatAiToolData(result) {
  return JSON.stringify(
    {
      mode: result.mode,
      selected_tool: result.selected_tool,
      tool_calls: result.tool_calls,
      source: result.chart_spec?.source,
      chart_type: result.chart_spec?.chart_type,
    },
    null,
    2,
  )
}

function formatAgentData(result) {
  return JSON.stringify(
    {
      run_id: result.run_id,
      intent: result.intent,
      confirm_required: result.confirm_required,
      tool_calls: result.tool_calls,
      draft_count: result.drafts?.length || 0,
      recommended_links: result.recommended_links,
    },
    null,
    2,
  )
}

function toolDisplayName(tool = '') {
  const labels = {
    autofill_project: '项目表单智能填写',
    compare_materials: '材料性能智能对比',
    generate_experiment_plan: '实验排程生成',
    'local-report-generator': '研发报告生成',
    'local-task-generator': '行动项生成',
    analyze_metric_deviation: '材料性能偏差研判',
    analyze_material_relationship: '材料五元关联研判',
    analyze_material_stage: '材料研发阶段研判',
    analyze_stage_gate: '材料阶段门准入研判',
    analyze_project_portfolio: '材料项目组合智能研判',
    analyze_material_initiation: '新材料立项智能研判',
    analyze_material_task: '材料研发任务调度智能研判',
    analyze_material_budget: '材料研发资金智能研判',
    analyze_material_milestone: '材料里程碑偏差智能研判',
    analyze_material_risk: '材料研发风险关闭智能研判',
    route_material_intent: '材料研发综合分析',
    query_material_database: '材料数据分析',
    generate_comparison_chart: '材料对比图表',
    'registered-ai-tools': '可视化分析工具',
    'remote-ai-chat': 'AI综合分析',
  }
  if (labels[tool]) return labels[tool]
  if (tool.startsWith('local-')) return '本地智能分析'
  return tool ? tool.replaceAll('_', ' ') : '智能分析'
}

function draftTypeLabel(type) {
  return {
    form_fill: '可填写表单',
    comparison: '材料对比结论',
    schedule: '研发排程',
    report: '业务报告',
    summary: '分析摘要',
    task_generation: '行动任务',
  }[type] || '可执行建议'
}

function draftStatusText(status) {
  return {
    pending: '待确认',
    confirmed: '已写入',
    discarded: '已放弃',
  }[status] || status
}

function draftSummary(draft) {
  const payload = draft.payload || {}
  if (draft.type === 'form_fill') {
    const fields = payload.fields || {}
    return `${fields.project_name || draft.title}；材料体系：${fields.material_family || '待确认'}`
  }
  if (draft.type === 'comparison') {
    return payload.recommendation || `推荐候选：${payload.best?.name || '待确认'}`
  }
  if (draft.type === 'schedule') {
    return `包含${payload.milestones?.length || 0}个里程碑和${payload.quality_gates?.length || 0}个质量门。`
  }
  if (draft.type === 'report') {
    return `包含${payload.sections?.length || 0}个章节、${payload.chart_data?.length || 0}组图表数据和行动项。`
  }
  if (draft.type === 'task_generation') {
    return `包含${payload.tasks?.length || 0}个可写入任务项。`
  }
  const findings = payload.findings?.slice(0, 2) || []
  return findings.length
    ? `${findings.map((item) => String(item).replace(/[。；]+$/u, '')).join('；')}。`
    : '已生成页面复核草稿。'
}

function renderDraftPreview(draft) {
  const payload = draft.payload || {}
  if (draft.type === 'form_fill') {
    const entries = Object.entries(payload.fields || {}).filter(([, value]) => value !== '' && value != null).slice(0, 8)
    return h('dl', { class: 'ai-draft-field-grid' }, entries.map(([key, value]) =>
      h('div', { key }, [
        h('dt', readableFieldLabel(key)),
        h('dd', readableValue(value)),
      ]),
    ))
  }

  if (draft.type === 'comparison') {
    return h('div', { class: 'ai-comparison-table' }, [
      h('div', { class: 'ai-preview-table-head' }, [
        h('span', '排序'), h('span', '候选材料'), h('span', '综合评分'),
      ]),
      ...(payload.matrix || []).slice(0, 5).map((item, index) =>
        h('div', { key: item.name || index, class: 'ai-comparison-row' }, [
          h('span', String(index + 1).padStart(2, '0')),
          h('strong', item.name || item.family || '候选材料'),
          h('div', [
            h('i', { style: { width: `${Math.max(6, Math.min(Number(item.score) || 0, 100))}%` } }),
            h('em', `${item.score ?? '-'} 分`),
          ]),
        ]),
      ),
    ])
  }

  if (draft.type === 'schedule') {
    return h('ol', { class: 'ai-milestone-list' }, (payload.milestones || []).map((item) =>
      h('li', { key: `${item.day}-${item.task}` }, [
        h('span', item.day),
        h('div', [h('strong', item.task), h('p', `${item.owner} / 交付：${item.output}`)]),
      ]),
    ))
  }

  if (draft.type === 'report') {
    return h('div', { class: 'ai-report-preview' }, [
      h('div', { class: 'ai-report-sections' }, (payload.sections || []).map((section) =>
        h('section', { key: section.heading }, [h('strong', section.heading), h('p', section.content)]),
      )),
      h('div', { class: 'ai-report-actions' }, [
        h('span', '建议行动'),
        ...(payload.actions || []).map((action, index) => h('p', { key: action }, `${index + 1}. ${action}`)),
      ]),
    ])
  }

  if (draft.type === 'task_generation') {
    return h('div', { class: 'ai-task-list' }, (payload.tasks || []).map((task) =>
      h('div', { key: `${task.owner}-${task.title}` }, [
        h('em', task.priority),
        h('strong', task.title),
        h('span', task.owner),
      ]),
    ))
  }

  const findings = payload.findings || []
  const risks = payload.risks || []
  const actions = payload.next_actions || []
  return h('div', { class: 'ai-summary-preview' }, [
    h('div', [h('span', '主要发现'), ...findings.map((item) => h('p', { key: item }, item))]),
    risks.length ? h('div', { class: 'is-risk' }, [h('span', '风险提示'), ...risks.map((item) => h('p', { key: item }, item))]) : null,
    h('div', [h('span', '下一步'), ...actions.map((item, index) => h('p', { key: item }, `${index + 1}. ${item}`))]),
  ])
}

function readableFieldLabel(key) {
  return {
    project_name: '项目名称',
    material_family: '材料体系',
    application: '应用方向',
    target_properties: '目标性能',
    recommended_experiments: '推荐实验',
    sample_rule: '样品编码规则',
    risk_flags: '风险提示',
    target_property: '目标指标',
  }[key] || key.replaceAll('_', ' ')
}

function readableValue(value) {
  if (Array.isArray(value)) return value.join('、')
  if (value && typeof value === 'object') return Object.values(value).join('、')
  return String(value)
}

function metricTextParts(metric) {
  const parts = String(metric).match(/^(.+?)\s+(.+)$/)
  return {
    label: parts ? parts[1] : '核心指标',
    value: parts ? parts[2] : metric,
  }
}

function metricTooltip(metric) {
  if (!metric.benchmark) return `${metric.caption}：${metric.detail}`
  return `${metric.benchmark.target}；${metric.benchmark.delta}；${metric.caption}：${metric.detail}`
}

function toggleMetricInspector(metric) {
  selectedMetricRaw.value = selectedMetricRaw.value === metric.raw ? '' : metric.raw
}

async function analyzeMetricDeviation(metric) {
  if (!metric?.benchmark || aiLoading.value) return
  chatInput.value = [
    `请对${activeModule.value.title}的“${metric.label}”进行新材料性能偏差分析。`,
    `当前值${metric.value}，目标规格${metric.benchmark.target}，判定为${metric.benchmark.verdict}，${metric.benchmark.delta}。`,
    `证据来源：${metric.detail}。`,
    '请从成分、结构、制备工艺和测试条件四个维度分析原因，给出复测条件、工艺修正建议，并说明对项目节点和下游中试的影响。',
  ].join('')
  await sendAi({ forceAgent: true })
}

function requestMetricRetest(metric) {
  if (!metric?.benchmark) return
  const supportsRetest = operationTemplate.value?.operations?.some((operation) => operation.key === 'retest_request')
  if (!supportsRetest) {
    ElMessage.warning('当前页面尚未配置复测申请流程')
    return
  }
  handleResearchAction({
    module_key: activeModule.value.key,
    operation_key: 'retest_request',
    label: `${metric.label}复测申请`,
    instruction: [
      `请根据${activeModule.value.title}当前“${metric.label}”结果自动填写复测申请。`,
      `原结果${metric.value}，目标规格${metric.benchmark.target}，${metric.benchmark.delta}。`,
      `证据来源：${metric.detail}。`,
      '复测范围需包含同批次平行样、原条件复现和跨设备对照。',
    ].join(''),
  })
}

function metricProgress(metric, moduleIndex, index) {
  const match = String(metric).match(/[\d.]+/)
  const numeric = match ? Number(match[0]) : 42 + moduleIndex + index * 11
  if (String(metric).includes('%')) return Math.min(Math.max(numeric, 8), 100)
  return 36 + ((Math.round(numeric) + moduleIndex * 7 + index * 13) % 58)
}

function metricProfile(module, model) {
  const semantics = materialSemanticsFor(module, model)
  return {
    kind: semantics.family === 'analysis' ? 'test-axis' : 'data-strip',
    labels: semantics.metrics,
    captions: ['研发主对象', '关联证据链', '当前决策出口'],
    details: semantics.context,
    accents: ['#22c1b8', '#3b82f6', '#c24170'],
  }
}

function categoryTraceTitle(module) {
  const moduleTitles = {
    'customer-samples': '客户规格 - 材料送样 - 反馈改进',
    competitor: '竞品基线 - 同条件对标 - 路线决策',
    'cost-supply': '材料BOM - 替代料验证 - 降本固化',
    'carbon-footprint': '核算边界 - 排放归集 - 减排验证',
  }
  if (moduleTitles[module.key]) return moduleTitles[module.key]
  const categoryTitles = {
    智能管理: 'AI工具调用 - 字段写入 - 人工复核',
    项目管理: '目标拆解 - 里程碑 - 风险处理',
    材料数据: '样品流转 - 数据绑定 - 追溯归档',
    实验与工艺: '参数窗口 - 批次执行 - 工艺固化',
    测试分析: '测试判读 - 复测校验 - 报告沉淀',
    材料专题: '材料体系 - 结构特征 - 应用场景',
    知识产权: '知识抽取 - 证据回链 - 成果固化',
    产业化协同: '客户需求 - 样品交付 - 成本验证',
    实验室管理: '资源预约 - 安全校验 - 设备释放',
    系统治理: '权限流程 - 审计记录 - 运行交付',
  }
  return categoryTitles[module.category] || '材料定义 - 证据绑定 - 结论固化'
}

function defaultTraceSteps(module) {
  return [
    { no: '01', title: '材料体系定义', text: `${module.title}建立成分、结构、样品和目标性能口径。` },
    { no: '02', title: '样品批次绑定', text: '关联配方、实验、表征、工艺和性能测试证据。' },
    { no: '03', title: '结构-工艺-性能判读', text: '生成对比、排程、风险或复测建议草稿。' },
    { no: '04', title: '研发结论固化', text: '人工确认后写入材料研发记录并进入研发闭环。' },
  ]
}

function groupAccent(category) {
  const map = {
    研发驾驶舱: '#22c1b8',
    智能管理: '#3b82f6',
    项目管理: '#f59e0b',
    材料数据: '#14b8a6',
    实验与工艺: '#06b6d4',
    测试分析: '#8b5cf6',
    材料专题: '#10b981',
    产业化协同: '#f97316',
    实验室管理: '#ef4444',
    系统治理: '#64748b',
  }
  return map[category] || '#22c1b8'
}

function categoryIcon(category) {
  const map = {
    研发驾驶舱: Monitor,
    智能管理: MagicStick,
    项目管理: Operation,
    材料数据: Collection,
    实验与工艺: SetUp,
    测试分析: DataAnalysis,
    材料专题: Notebook,
    产业化协同: OfficeBuilding,
    实验室管理: Platform,
    系统治理: Setting,
  }
  return map[category] || DataBoard
}

function moduleIcon(item) {
  const title = item.title || ''
  if (item.pageType === 'cockpit') return Odometer
  if (title.includes('工作台')) return Monitor
  if (title.includes('AI') || title.includes('智能')) return MagicStick
  if (title.includes('项目') || title.includes('里程碑') || title.includes('任务')) return Operation
  if (title.includes('配方') || title.includes('样品') || title.includes('结构') || title.includes('材料')) return Collection
  if (title.includes('实验') || title.includes('工艺') || title.includes('批次')) return SetUp
  if (title.includes('测试') || title.includes('性能') || title.includes('分析')) return Histogram
  if (title.includes('报告') || title.includes('导出') || title.includes('记录')) return Document
  if (title.includes('权限') || title.includes('审计')) return Setting
  if (title.includes('安全') || title.includes('风险')) return Finished
  if (title.includes('排程') || title.includes('预约')) return Stopwatch
  if (title.includes('趋势') || title.includes('预警')) return TrendCharts
  return Files
}
</script>
