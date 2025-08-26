<template>
  <div class="bg-gray-50 min-h-screen">
    <div class="flex h-screen">
      <!-- 左侧导航栏 -->
      <div class="w-20 bg-white border-r border-gray-200 flex flex-col">
        <div class="flex flex-col items-center gap-4 py-6 flex-1">
          <!-- Logo -->
          <div class="w-[4.8rem] h-[4.8rem] mb-2">
            <img 
              src="https://static.readdy.ai/image/f101521a532d07b220895d5bc2100863/4c05adbf2b194de3e81c18dd729979ce.png" 
              alt="灵枢膳养logo" 
              class="w-full h-full object-contain"
            >
          </div>
          
          <!-- 导航链接 -->
          <router-link 
            to="/major" 
            class="w-12 h-12 bg-white rounded-xl flex items-center justify-center cursor-pointer hover:bg-gray-50 transition-colors"
          >
            <i class="ri-message-3-line text-gray-600 text-xl"></i>
          </router-link>
          
          <router-link 
            to="/3dmodel" 
            class="w-12 h-12 bg-white rounded-xl flex items-center justify-center cursor-pointer hover:bg-gray-50 transition-colors"
          >
            <i class="ri-body-scan-line text-gray-600 text-xl"></i>
          </router-link>
          
          <router-link 
            to="/medical" 
            class="w-12 h-12 bg-white rounded-xl flex items-center justify-center cursor-pointer hover:bg-gray-50 transition-colors"
          >
            <i class="ri-book-2-line text-gray-600 text-xl"></i>
          </router-link>
          
          <!-- 当前选中导航 -->
          <div class="w-12 h-12 bg-primary rounded-xl flex items-center justify-center cursor-pointer border-l-2 border-primary">
            <i class="ri-restaurant-2-line text-white text-xl"></i>
          </div>
        </div>
      </div>

      <!-- 右侧主内容区 -->
      <div class="flex-1 overflow-y-auto">
        <div class="p-8">
          <!-- 页面标题 -->
          <div class="mb-8">
            <h1 class="text-2xl font-bold text-gray-900 mb-2">灵枢膳养 · 健康饮食</h1>
            <p class="text-gray-600">为您提供个性化的营养饮食方案，助力健康生活</p>
          </div>

          <!-- 人群选择按钮区 -->
          <div class="mb-8">
            <h2 class="text-xl font-semibold text-gray-900 mb-6">专属人群饮食方案</h2>
            <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-3">
              <button 
                v-for="personType in personTypes" 
                :key="personType.type"
                @click="selectPersonType(personType.type)"
                class="w-full cursor-pointer px-4 py-3 rounded-full border transition-all whitespace-nowrap text-sm text-center"
                :class="currentPersonType === personType.type 
                  ? 'bg-primary text-white border-primary' 
                  : 'bg-white text-gray-700 border-gray-200 hover:border-primary hover:bg-primary hover:text-white'"
              >
                {{ personType.name }}
              </button>
            </div>
          </div>

          <!-- 营养建议 + 推荐食谱 区域 -->
          <div class="flex flex-col gap-6 mb-8">
            <!-- 专属营养建议 -->
            <div class="bg-white rounded-2xl p-6 shadow-sm border border-gray-100">
              <div class="flex items-center gap-3 mb-4">
                <div class="w-10 h-10 bg-green-100 rounded-xl flex items-center justify-center">
                  <i class="ri-heart-pulse-line text-green-600 text-xl"></i>
                </div>
                <h2 class="text-lg font-semibold text-gray-900">您的专属营养建议</h2>
              </div>
              <div class="space-y-4">
                <div 
                  v-for="advice in currentNutritionAdvice" 
                  :key="advice.title"
                  class="flex items-start gap-3"
                >
                  <div class="w-2 h-2 bg-primary rounded-full mt-2 flex-shrink-0"></div>
                  <div>
                    <p class="text-sm font-medium text-gray-900">{{ advice.title }}</p>
                    <p class="text-xs text-gray-600">{{ advice.desc }}</p>
                  </div>
                </div>
                <!-- 小贴士 -->
                <div class="bg-blue-50 rounded-lg p-3 mt-4">
                  <p class="text-xs text-blue-700">{{ currentTip }}</p>
                </div>
              </div>
            </div>

            <!-- 今日推荐食谱 -->
            <div class="bg-white rounded-2xl p-6 shadow-sm border border-gray-100">
              <div class="flex items-center justify-between mb-4">
                <div class="flex items-center gap-3">
                  <div class="w-10 h-10 bg-orange-100 rounded-xl flex items-center justify-center">
                    <i class="ri-restaurant-line text-orange-600 text-xl"></i>
                  </div>
                  <h2 class="text-lg font-semibold text-gray-900">今日推荐食谱</h2>
                </div>
                <button 
                  @click="refreshRecipes"
                  class="w-8 h-8 bg-gray-100 rounded-lg flex items-center justify-center hover:bg-gray-200 transition-colors"
                  :class="{ 'animate-spin': refreshing }"
                >
                  <i class="ri-refresh-line text-gray-600"></i>
                </button>
              </div>
              <!-- 食谱容器 -->
              <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div 
                  v-for="(recipe, index) in currentRecipes" 
                  :key="index"
                  class="recipe-card flex flex-col bg-white border border-gray-100 rounded-2xl p-4 shadow-sm"
                >
                  <div 
                    class="w-full h-48 rounded-xl mb-3 bg-gray-200 bg-cover bg-center"
                    :style="{ backgroundImage: `url(${getRecipeImage(recipe.img, index)})` }"
                  ></div>
                  <div class="flex-1">
                    <p class="text-sm font-medium text-gray-900 mb-1">{{ recipe.name }}</p>
                    <p class="text-xs text-gray-600">{{ recipe.desc }}</p>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 饮食禁忌提醒 -->
          <div class="bg-white rounded-2xl p-6 shadow-sm border border-gray-100">
            <div class="flex items-center gap-3 mb-6">
              <div class="w-10 h-10 bg-red-100 rounded-xl flex items-center justify-center">
                <i class="ri-alert-line text-red-600 text-xl"></i>
              </div>
              <h2 class="text-xl font-semibold text-gray-900">饮食禁忌提醒</h2>
            </div>
            <div class="flex flex-wrap gap-4">
              <div 
                v-for="restriction in currentRestrictions" 
                :key="restriction.type"
                class="flex-1 min-w-[250px] rounded-xl p-4 border"
                :class="[
                  restriction.color === 'red' ? 'bg-red-50 border-red-100' : '',
                  restriction.color === 'orange' ? 'bg-orange-50 border-orange-100' : '',
                  restriction.color === 'yellow' ? 'bg-yellow-50 border-yellow-100' : ''
                ]"
              >
                <div class="flex items-center gap-3 mb-2">
                  <i 
                    class="ri-close-circle-line"
                    :class="[
                      restriction.color === 'red' ? 'text-red-600' : '',
                      restriction.color === 'orange' ? 'text-orange-600' : '',
                      restriction.color === 'yellow' ? 'text-yellow-600' : ''
                    ]"
                  ></i>
                  <h3 
                    class="text-sm font-semibold"
                    :class="[
                      restriction.color === 'red' ? 'text-red-800' : '',
                      restriction.color === 'orange' ? 'text-orange-800' : '',
                      restriction.color === 'yellow' ? 'text-yellow-800' : ''
                    ]"
                  >
                    {{ restriction.type }}
                  </h3>
                </div>
                <p 
                  class="text-xs mb-2"
                  :class="[
                    restriction.color === 'red' ? 'text-red-700' : '',
                    restriction.color === 'orange' ? 'text-orange-700' : '',
                    restriction.color === 'yellow' ? 'text-yellow-700' : ''
                  ]"
                >
                  {{ restriction.desc }}
                </p>
                <div class="flex flex-wrap gap-1">
                  <span 
                    v-for="item in restriction.items" 
                    :key="item"
                    class="px-2 py-1 rounded text-xs"
                    :class="[
                      restriction.color === 'red' ? 'bg-red-100 text-red-700' : '',
                      restriction.color === 'orange' ? 'bg-orange-100 text-orange-700' : '',
                      restriction.color === 'yellow' ? 'bg-yellow-100 text-yellow-700' : ''
                    ]"
                  >
                    {{ item }}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'

export default {
  name: 'Health',
  setup() {
    // 人群类型
    const personTypes = ref([
      { type: 'diabetes', name: '糖尿病患者' },
      { type: 'pregnant', name: '孕妇' },
      { type: 'weightloss', name: '减肥人员' },
      { type: 'hyperlipidemia', name: '高血脂患者' },
      { type: 'hypertension', name: '高血压患者' },
      { type: 'elderly', name: '老年人' },
      { type: 'digestive', name: '消化系统疾病' },
      { type: 'recovery', name: '术后恢复' },
      { type: 'wellness', name: '养生人员' },
      { type: 'custom', name: '个性化定制' }
    ])

    // 各人群饮食数据
    const personTypeData = ref({
      diabetes: {
        nutrition: [
          { title: '控制碳水化合物', desc: '建议每餐碳水化合物 30-45g，选择低血糖指数食物' },
          { title: '优质蛋白质', desc: '每日摄入 1.0-1.2g/kg体重，鱼类、瘦肉、豆制品' },
          { title: '膳食纤维', desc: '每日 25-35g，有助于血糖控制和消化' }
        ],
        recipes: [
          { name: '早餐：无糖燕麦粥', desc: '燕麦 + 坚果 + 肉桂 | 约 280 卡路里', img: 'sugar free oatmeal with nuts and cinnamon healthy breakfast on white background' },
          { name: '午餐：蒸鸡胸配蔬菜', desc: '鸡胸肉 + 西兰花 + 胡萝卜 | 约 420 卡路里', img: 'steamed chicken breast with vegetables healthy lunch on white background' },
          { name: '晚餐：清汤鱼片', desc: '鲈鱼 + 冬瓜 + 豆腐 | 约 350 卡路里', img: 'clear fish soup with winter melon healthy dinner on white background' }
        ],
        restrictions: [
          { type: '高糖食物', desc: '糖尿病患者应严格避免', items: ['糖果', '蛋糕', '甜饮料'], color: 'red' },
          { type: '精制淀粉', desc: '快速升糖食物需控制', items: ['白米饭', '白面包', '方便面'], color: 'orange' }
        ],
        tip: '💡 建议餐后 1-2 小时监测血糖，保持血糖稳定在正常范围'
      },
      pregnant: {
        nutrition: [
          { title: '叶酸补充', desc: '每日 600-800μg，预防胎儿神经管缺陷' },
          { title: '优质蛋白质', desc: '每日额外增加 25g，鸡蛋、鱼类、奶制品' },
          { title: '钙质摄入', desc: '每日 1000-1300mg，保证胎儿骨骼发育' }
        ],
        recipes: [
          { name: '早餐：牛奶燕麦粥', desc: '燕麦 + 牛奶 + 坚果 | 约 350 卡路里', img: 'milk oatmeal with nuts healthy pregnancy breakfast on white background' },
          { name: '午餐：三文鱼蒸蛋', desc: '三文鱼 + 鸡蛋 + 菠菜 | 约 480 卡路里', img: 'salmon steamed egg with spinach healthy pregnancy lunch on white background' },
          { name: '晚餐：鸡汤面条', desc: '鸡汤 + 面条 + 青菜 | 约 420 卡路里', img: 'chicken noodle soup with vegetables healthy pregnancy dinner on white background' }
        ],
        restrictions: [
          { type: '生冷食物', desc: '孕期应避免食用', items: ['生鱼片', '生鸡蛋', '未熟肉类'], color: 'red' },
          { type: '高汞鱼类', desc: '影响胎儿神经发育', items: ['鲨鱼', '金枪鱼', '旗鱼'], color: 'yellow' }
        ],
        tip: '💡 孕期营养要均衡，少食多餐，注意补充维生素和矿物质'
      },
      weightloss: {
        nutrition: [
          { title: '控制热量摄入', desc: '每日热量赤字 300-500 卡路里，科学减重' },
          { title: '高蛋白饮食', desc: '每日 1.2-1.6g/kg体重，增加饱腹感' },
          { title: '低脂高纤', desc: '选择低脂食物，增加膳食纤维摄入' }
        ],
        recipes: [
          { name: '早餐：蔬菜蛋白杯', desc: '鸡蛋白 + 蔬菜 + 全麦吐司 | 约 250 卡路里', img: 'vegetable egg white cup with whole grain toast healthy weight loss breakfast on white background' },
          { name: '午餐：鸡胸肉沙拉', desc: '鸡胸肉 + 混合蔬菜 + 柠檬汁 | 约 380 卡路里', img: 'chicken breast salad with mixed vegetables healthy weight loss lunch on white background' },
          { name: '晚餐：蒸蔬菜拼盘', desc: '西兰花 + 胡萝卜 + 豆腐 | 约 280 卡路里', img: 'steamed vegetable platter with tofu healthy weight loss dinner on white background' }
        ],
        restrictions: [
          { type: '高热量食物', desc: '减肥期间应避免', items: ['油炸食品', '甜点', '含糖饮料'], color: 'red' },
          { type: '精制碳水', desc: '容易储存为脂肪', items: ['白米饭', '面包', '面条'], color: 'orange' }
        ],
        tip: '💡 减肥要循序渐进，配合适量运动，每周减重 0.5-1kg 为宜'
      }
      // 可以继续添加其他人群数据...
    })

    // 当前状态
    const currentPersonType = ref('diabetes')
    const refreshing = ref(false)

    // 计算属性
    const currentData = computed(() => {
      return personTypeData.value[currentPersonType.value] || personTypeData.value.diabetes
    })

    const currentNutritionAdvice = computed(() => {
      return currentData.value.nutrition || []
    })

    const currentRecipes = computed(() => {
      return currentData.value.recipes || []
    })

    const currentRestrictions = computed(() => {
      return currentData.value.restrictions || []
    })

    const currentTip = computed(() => {
      return currentData.value.tip || ''
    })

    // 方法
    const selectPersonType = (type) => {
      currentPersonType.value = type
    }

    const refreshRecipes = () => {
      refreshing.value = true
      setTimeout(() => {
        refreshing.value = false
        // 这里可以添加重新获取食谱的逻辑
      }, 500)
    }

    const getRecipeImage = (imageQuery, index) => {
      // 使用 readdy.ai 的图片搜索服务
      return `https://readdy.ai/api/search-image?query=${encodeURIComponent(imageQuery)}&width=400&height=300&seq=${currentPersonType.value}${index}&orientation=landscape`
    }

    // 组件挂载时默认加载糖尿病患者数据
    onMounted(() => {
      selectPersonType('diabetes')
    })

    return {
      personTypes,
      currentPersonType,
      refreshing,
      currentNutritionAdvice,
      currentRecipes,
      currentRestrictions,
      currentTip,
      selectPersonType,
      refreshRecipes,
      getRecipeImage
    }
  }
}
</script>

<style scoped>
/* 确保食谱卡片样式统一 */
.recipe-card {
  display: flex;
  flex-direction: column;
  background-color: white;
  border-radius: 16px;
  border: 1px solid #f3f4f6;
  box-shadow: 0 1px 2px rgba(0,0,0,0.05);
  padding: 1rem;
}

/* 旋转动画 */
@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

.animate-spin {
  animation: spin 1s linear infinite;
}

/* 滚动条样式 */
::-webkit-scrollbar {
  width: 6px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
}

::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}
</style>
