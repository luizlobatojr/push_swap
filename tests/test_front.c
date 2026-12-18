/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   test_front.c                                       :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/16 05:16:16 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/16 19:41:24 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "push_swap.h"
#include <stdio.h>

int	main(void)
{
	t_stack	a;
	t_node	*node;

	ft_stack_init(&a);
	node = ft_node_new(20);
	ft_stack_add_front(&a, node);
	node = ft_node_new(10);
	ft_stack_add_front(&a, node);
	printf("TOP: %d\n", a.top->value);
	printf("NEXT: %d\n", a.top->next->value);
	printf("SIZE: %d\n", a.size);
	free(a.top->next);
	free(a.top);
	return (0);
}
