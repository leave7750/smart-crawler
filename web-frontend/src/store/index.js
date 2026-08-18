import { createStore } from 'vuex';
import tasks from './modules/tasks.js';
import data from './modules/data.js';
import websocket from './modules/websocket.js';

export default createStore({
  modules: {
    tasks,
    data,
    websocket
  },
  
  state: {
    loading: false,
    error: null,
    user: null
  },
  
  mutations: {
    SET_LOADING(state, loading) {
      state.loading = loading;
    },
    
    SET_ERROR(state, error) {
      state.error = error;
    },
    
    CLEAR_ERROR(state) {
      state.error = null;
    },
    
    SET_USER(state, user) {
      state.user = user;
    }
  },
  
  actions: {
    setLoading({ commit }, loading) {
      commit('SET_LOADING', loading);
    },
    
    setError({ commit }, error) {
      commit('SET_ERROR', error);
    },
    
    clearError({ commit }) {
      commit('CLEAR_ERROR');
    }
  },
  
  getters: {
    isLoading: state => state.loading,
    hasError: state => !!state.error,
    errorMessage: state => state.error,
    currentUser: state => state.user
  }
});